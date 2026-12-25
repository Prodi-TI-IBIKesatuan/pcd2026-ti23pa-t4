"""Demo Gradio untuk Digitalisasi Dokumen: OCR Struk dan Nota Belanja.

Jalankan lokal: pip install -r requirements.txt && python app.py  (buka http://127.0.0.1:7860)
Deploy: unggah isi folder app/ ke Hugging Face Spaces (SDK Gradio). Lihat README.md di folder ini.
"""
from __future__ import annotations

import os
import pathlib
import re

import cv2
import easyocr
import gradio as gr
import numpy as np

MODE = "gambar_teks"  # gambar_teks | gambar_gambar | galeri
JUDUL = "Digitalisasi Dokumen: OCR Struk dan Nota Belanja"
KETERANGAN = "Unggah foto struk, tampilkan dokumen yang sudah diluruskan, teks, tanggal, dan total."
FOLDER = pathlib.Path(__file__).parent
CONTOH = sorted(
    str(p)
    for p in (FOLDER / "contoh").glob("*")
    if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}
)

_BULAN = {
    "jan": "01", "feb": "02", "mar": "03", "apr": "04", "may": "05", "jun": "06",
    "jul": "07", "aug": "08", "sep": "09", "oct": "10", "nov": "11", "dec": "12",
}

_MATA_UANG_RE = r"\b(?:rm|rp|myr|idr|sgd)\b|\$|€"

_BUKAN_TOTAL = re.compile(
    r"(?i)\b(?:tax|gst|sst|rounding|round|change|cash|paid|tender|sub\s*-?\s*total)\b"
)

_READER: easyocr.Reader | None = None


def _ambil_reader() -> easyocr.Reader:
    global _READER
    if _READER is None:
        gpu = os.getenv("EASYOCR_GPU", "auto").lower()
        if gpu == "true":
            use_gpu = True
        elif gpu == "false":
            use_gpu = False
        else:
            try:
                import torch
                use_gpu = torch.cuda.is_available()
            except Exception:
                use_gpu = False
        _READER = easyocr.Reader(["en"], gpu=use_gpu)
    return _READER


def _format_total_gt_like(val: float) -> str:
    s = f"{val:.2f}".rstrip("0").rstrip(".")
    if "." not in s:
        s += ".0"
    return s


def _normalisasi_angka_uang(raw: str, max_val: float = 50_000.0) -> str:
    s = re.sub(r"[^\d.,]", "", raw or "").strip()
    if not s:
        return ""
    if "." in s and "," in s:
        s = s.replace(".", "").replace(",", ".") if s.rfind(",") > s.rfind(".") else s.replace(",", "")
    elif "," in s:
        bagian = s.split(",")
        s = "".join(bagian[:-1]) + "." + bagian[-1] if len(bagian[-1]) <= 2 else s.replace(",", "")
    elif "." in s:
        bagian = s.split(".")
        if len(bagian) == 2 and len(bagian[-1]) == 3:
            s = "".join(bagian)
    try:
        val = float(s)
        if val <= 0 or val > max_val:
            return ""
        return _format_total_gt_like(val)
    except ValueError:
        return ""


def _ekstrak_tanggal(teks: str) -> str:
    t = teks or ""
    t_norm = re.sub(r"(?<=\d)[Oo](?=\d)", "0", t)

    # 1. DD/MM/YYYY atau DD-MM-YYYY
    for m in re.finditer(r"\b(\d{1,2})\s*[/-]\s*(\d{1,2})\s*[/-]\s*(20\d{2}|19\d{2})\b", t_norm):
        d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if 1 <= mo <= 12 and 1 <= d <= 31:
            return f"{y:04d}-{mo:02d}-{d:02d}"

    # 2. YYYY-MM-DD atau YYYY/MM/DD
    m = re.search(r"\b(20\d{2}|19\d{2})\s*[/-]\s*(\d{1,2})\s*[/-]\s*(\d{1,2})\b", t_norm)
    if m:
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if 1 <= mo <= 12 and 1 <= d <= 31:
            return f"{y:04d}-{mo:02d}-{d:02d}"

    # 3. DD MMM YYYY (contoh: 22 MAR 2018)
    m = re.search(r"\b(\d{1,2})\s+([A-Za-z]{3,9})\s+(20\d{2}|19\d{2})\b", t_norm)
    if m:
        d = int(m.group(1))
        mo = _BULAN.get(m.group(2)[:3].lower())
        if mo and 1 <= d <= 31:
            return f"{int(m.group(3)):04d}-{mo}-{d:02d}"

    return ""


def _ekstrak_isian(teks: str, mata_uang_re: str = _MATA_UANG_RE) -> dict:
    uang = r"(?<![A-Za-z0-9])\d[\d.,]*[.,]\d{2}(?!\d)"
    baris = [b.strip() for b in (teks or "").splitlines() if b.strip()]
    utama, umum, cadangan = [], [], []

    for i, b in enumerate(baris):
        if re.search(r"(?i)sub\s*-?\s*tota", b):
            continue
        if re.search(r"(?i)(nett\s*total|total\s*amt\s*payable|amount\s*due|grand\s*total|[tl1i][o0c]ta[l1i])", b):
            jendela = " ".join(baris[i:min(i + 2, len(baris))])
            cocok = re.findall(uang, b) or re.findall(uang, jendela)
            if not cocok:
                continue
            angka = _normalisasi_angka_uang(cocok[-1])
            if not angka:
                continue

            konteks = f"{b} {jendela}"
            ada_label_kuat = bool(
                re.search(r"(?i)nett\s*total|total\s*amt\s*payable|amount\s*due|grand\s*total", konteks)
            )
            ada_mata_uang = bool(re.search(rf"(?i)(?:incl|{mata_uang_re})", konteks))
            kena_pajak_dll = bool(_BUKAN_TOTAL.search(b))

            if ada_label_kuat or (ada_mata_uang and not kena_pajak_dll):
                utama.append(angka)
            elif not kena_pajak_dll:
                umum.append(angka)
            else:
                cadangan.append(angka)

    if utama:
        total = utama[-1]
    elif umum:
        total = umum[-1]
    elif cadangan:
        total = cadangan[-1]
    else:
        total = ""

    tanggal = _ekstrak_tanggal(teks)
    return {"tanggal": tanggal, "total": total}


def _gambar_overlay_ocr(citra_bgr: np.ndarray, deteksi: list) -> np.ndarray:
    kanvas = citra_bgr.copy()
    for item in deteksi:
        if not isinstance(item, (list, tuple)) or len(item) < 2:
            continue
        box = np.array(item[0], dtype=np.int32).reshape((-1, 1, 2))
        cv2.polylines(kanvas, [box], isClosed=True, color=(0, 200, 0), thickness=2)
    return kanvas


def metode_modern(citra_bgr: np.ndarray):
    """Metode modern (EasyOCR).

    Masukan: citra BGR uint8.
    Keluaran: (teks, isian, citra_overlay_bgr).
    """
    reader = _ambil_reader()
    citra_rgb = cv2.cvtColor(citra_bgr, cv2.COLOR_BGR2RGB)
    deteksi = reader.readtext(citra_rgb, detail=1, paragraph=False)
    baris = [str(item[1]).strip() for item in deteksi if len(item) >= 2 and str(item[1]).strip()]
    teks = "\n".join(baris)
    isian = _ekstrak_isian(teks)
    overlay = _gambar_overlay_ocr(citra_bgr, deteksi)
    return teks, isian, overlay


def proses(citra_bgr: np.ndarray):
    """Masukan: citra BGR uint8. Keluaran sesuai MODE."""
    teks, isian, overlay = metode_modern(citra_bgr)
    ringkasan = (
        f"Tanggal : {isian['tanggal'] or '-'}\n"
        f"Total   : {isian['total'] or '-'}\n\n"
        f"--- Teks Lengkap ---\n{teks}"
    )
    if MODE == "gambar_teks":
        return overlay, ringkasan
    if MODE == "galeri":
        return [(overlay, f"Tanggal: {isian['tanggal'] or '-'} | Total: {isian['total'] or '-'}")]
    return overlay


def _rgb(bgr):
    return cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)


def jalankan(citra_rgb):
    if citra_rgb is None:
        raise gr.Error("Unggah citra terlebih dahulu.")
    hasil = proses(cv2.cvtColor(citra_rgb, cv2.COLOR_RGB2BGR))
    if MODE == "gambar_teks":
        citra, teks = hasil
        return _rgb(citra), teks
    if MODE == "galeri":
        return [(_rgb(c), k) for c, k in hasil]
    return _rgb(hasil)


with gr.Blocks(title=JUDUL) as demo:
    gr.Markdown(f"# {JUDUL}\n{KETERANGAN}")
    with gr.Row():
        masukan = gr.Image(label="Citra masukan", type="numpy")
        if MODE == "gambar_teks":
            with gr.Column():
                keluaran = [gr.Image(label="Hasil"), gr.Textbox(label="Teks terbaca", lines=16)]
        elif MODE == "galeri":
            keluaran = [gr.Gallery(label="Citra paling mirip", columns=5)]
        else:
            keluaran = [gr.Image(label="Hasil")]
    tombol = gr.Button("Proses", variant="primary")
    tombol.click(jalankan, masukan, keluaran if len(keluaran) > 1 else keluaran[0])
    if CONTOH:
        gr.Examples(CONTOH, masukan)

if __name__ == "__main__":
    demo.launch()
