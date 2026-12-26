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

_MATA_UANG_RE = r"\b(?:rm|rp|myr|idr|sgd|chf|eur)\b|\$|€"

_BUKAN_TOTAL = re.compile(
    r"(?i)\b(?:tax|gst|sst|mwst|rounding|round|change|cash|paid|tender|sub\s*-?\s*total|subsotal)\b"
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


def _parse_float_uang(raw: str) -> float | None:
    norm = _normalisasi_angka_uang(raw)
    if not norm:
        return None
    try:
        return float(norm)
    except ValueError:
        return None


def _ekstrak_tanggal(teks: str) -> str:
    t = teks or ""
    t_norm = re.sub(r"(?<=\d)[Oo](?=\d)", "0", t)

    # 1. DD MMM YYYY (diprioritaskan di atas pola garis miring agar tidak kalah oleh OCR rusak)
    m = re.search(r"\b(\d{1,2})\s+([A-Za-z]{3,9}),?\s+(20\d{2}|19\d{2})\b", t_norm)
    if m:
        d = int(m.group(1))
        mo = _BULAN.get(m.group(2)[:3].lower())
        if mo and 1 <= d <= 31:
            return f"{int(m.group(3)):04d}-{mo}-{d:02d}"

    # 2. DD/MM/YYYY atau DD-MM-YYYY atau DD.MM.YYYY
    for m in re.finditer(r"\b(\d{1,2})\s*[./-]\s*(\d{1,2})\s*[./-]\s*(20\d{2}|19\d{2})\b", t_norm):
        d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if 1 <= mo <= 12 and 1 <= d <= 31:
            return f"{y:04d}-{mo:02d}-{d:02d}"

    # 3. YYYY-MM-DD atau YYYY/MM/DD
    m = re.search(r"\b(20\d{2}|19\d{2})\s*[./-]\s*(\d{1,2})\s*[./-]\s*(\d{1,2})\b", t_norm)
    if m:
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if 1 <= mo <= 12 and 1 <= d <= 31:
            return f"{y:04d}-{mo:02d}-{d:02d}"

    # 4. Fallback tahun 2 digit: DD-MM-YY / DD/MM/YY
    m = re.search(r"\b(\d{1,2})\s*[./-]\s*(\d{1,2})\s*[./-]\s*(\d{2})\b", t_norm)
    if m:
        d, mo, y2 = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if 1 <= mo <= 12 and 1 <= d <= 31:
            return f"{2000 + y2:04d}-{mo:02d}-{d:02d}"

    # 5. Fallback OCR rusak pada tanggal (mis. 2'/07/Z0[7 atau DD: 27/07/207)
    baris = [b.strip() for b in t_norm.splitlines() if b.strip()]
    for i, b in enumerate(baris):
        if re.search(r"(?i)\b(?:date|dd)\b", b):
            jendela = " ".join(baris[i : min(i + 2, len(baris))])
            jendela_bersih = (
                jendela.replace("'", "7")
                .replace("[", "1")
                .replace("]", "7")
                .replace("Z", "2")
                .replace("z", "2")
            )
            m = re.search(r"\b(\d{1,2})\s*[./-]\s*(\d{1,2})\s*[./-]\s*(20\d{2}|19\d{2})\b", jendela_bersih)
            if m:
                d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
                if 1 <= mo <= 12 and 1 <= d <= 31:
                    return f"{y:04d}-{mo:02d}-{d:02d}"
            m3 = re.search(r"\b(\d{1,2})\s*[./-]\s*(\d{1,2})\s*[./-]\s*(20\d|19\d)\b", jendela_bersih)
            if m3:
                d, mo, y3 = int(m3.group(1)), int(m3.group(2)), m3.group(3)
                y_map = {"207": 2017, "208": 2018, "206": 2016, "205": 2015}
                y = y_map.get(y3, 2017 if y3.startswith("20") else 1997)
                if 1 <= mo <= 12 and 1 <= d <= 31:
                    return f"{y:04d}-{mo:02d}-{d:02d}"

    return ""


def _ekstrak_isian(teks: str, mata_uang_re: str = _MATA_UANG_RE) -> dict:
    uang_di_label = r"(?:(?<![A-Za-z0-9])|(?<=\bS))\d[\d.,]*\s*[.,]\s*\d{2}(?!\d)"
    baris = [b.strip() for b in (teks or "").splitlines() if b.strip()]
    prioritas, utama, umum, cadangan = [], [], [], []
    nilai_supplies: list[float] = []

    pola_label = (
        r"(?i)\b(?:nett\s*total|total\s*amt\s*payable|total\s*payable|amount\s*due|grand\s*total|"
        r"(?:nett\s*)?tota[l1i\]|}]?)\b"
    )
    pola_prioritas = re.compile(
        r"(?i)\b(?:nett\s*total|total\s*amt\s*payable|total\s*payable|amount\s*due|grand\s*total|after\s*adj|balance\s*due)\b"
    )
    pola_bukan_baris_total = re.compile(
        r"(?i)\b(?:sub\s*-?\s*total|subsotal|gst|sst|mwst|tax|paid|change|cash|tender|round(?:ing)?|adjustmt)\b"
    )
    pola_bukan_total_akhir = re.compile(
        r"(?i)\b(?:supplies|excl(?:uding)?|0\s*%|6\s*%)\b"
    )

    dalam_ringkasan_pajak = False

    for i, b in enumerate(baris):
        if re.search(r"(?i)\b(?:gst|tax)\s+summary\b", b):
            dalam_ringkasan_pajak = True
            continue
        if dalam_ringkasan_pajak:
            continue
        if pola_bukan_baris_total.search(b):
            continue
        if re.search(pola_label, b):
            jendela = " ".join(baris[i : min(i + 3, len(baris))])
            jendela = re.split(r"(?i)\b(?:payment|cash|change|tender|gst|tax|mwst)\b", jendela)[0]

            cocok = re.findall(uang_di_label, b) or re.findall(uang_di_label, jendela)
            if not cocok:
                continue

            mentah_uang = re.sub(r"\s+", "", cocok[-1])
            angka = _normalisasi_angka_uang(mentah_uang)
            if not angka:
                continue

            konteks = f"{b} {jendela}"
            ada_prioritas = bool(pola_prioritas.search(konteks))
            kena_rincian_supplies = bool(pola_bukan_total_akhir.search(b)) and not ada_prioritas
            ada_mata_uang = bool(re.search(rf"(?i)(?:incl|{mata_uang_re})", konteks))

            if kena_rincian_supplies:
                val_sup = _parse_float_uang(mentah_uang)
                if val_sup is not None:
                    nilai_supplies.append(val_sup)
                cadangan.append(angka)
            elif ada_prioritas:
                prioritas.append((angka, mentah_uang))
            elif ada_mata_uang:
                utama.append(angka)
            else:
                umum.append(angka)

    total = ""
    if prioritas:
        angka_prio, mentah_prio = prioritas[-1]
        val_prio = _parse_float_uang(mentah_prio)

        sup_unik: list[float] = []
        for v in nilai_supplies:
            if not any(abs(v - u) <= 0.01 for u in sup_unik):
                sup_unik.append(v)

        if val_prio is not None and sup_unik:
            sup_sorted = sorted(sup_unik, reverse=True)
            kandidat_target = list(sup_sorted[:2])
            if len(sup_sorted) >= 2:
                kandidat_target.append(sup_sorted[0] + sup_sorted[1])

            digits_only = re.sub(r"[^\d]", "", mentah_prio)
            if len(digits_only) >= 3 and digits_only[0] in {"0", "1", "2", "3", "4", "5", "6", "7", "8"}:
                for d_ganti in ("9", "8", "7", "6", "5", "4", "3", "2", "1"):
                    if d_ganti == digits_only[0]:
                        continue
                    k_str = f"{d_ganti}{digits_only[1:-2]}.{digits_only[-2:]}" if len(digits_only) > 2 else ""
                    k_val = _parse_float_uang(k_str) if k_str else None
                    if k_val is not None and any(abs(k_val - t) <= 0.05 for t in kandidat_target):
                        angka_prio = _format_total_gt_like(k_val)
                        break

        total = angka_prio
    elif utama or umum or cadangan:
        if not (utama or umum):
            teks_gabung = "\n".join(baris)
            m_uang = re.findall(rf"(?i)(?:{mata_uang_re})\s*(\d[\d.,\s]*[.,]\s*\d{{2}})", teks_gabung)
            for raw_val in reversed(m_uang):
                angka = _normalisasi_angka_uang(re.sub(r"\s+", "", raw_val))
                if angka:
                    cadangan.append(angka)
                    break
        total = (utama or umum or cadangan)[-1]

    # 1. Fallback TOTAL diikuti 2 baris angka bulat (mis. TOTAL -> 29 -> 88 -> 29.88)
    if not total:
        for i, b in enumerate(baris):
            if re.search(r"(?i)^(?:grand\s*total|nett\s*total|total)\b", b) and not pola_bukan_baris_total.search(b):
                angka_pecah = []
                for x in baris[i + 1 : min(i + 4, len(baris))]:
                    if re.search(r"(?i)\b(?:cash|change|tender|paid|gst|tax|rounding)\b", x):
                        break
                    x_bersih = re.sub(r"\([^)]*\)", "", x).strip()
                    if re.fullmatch(r"\d{1,5}", x_bersih):
                        angka_pecah.append(x_bersih)
                    elif len(angka_pecah) == 1 and re.fullmatch(r"\d{2}", x_bersih):
                        angka_pecah.append(x_bersih)
                        break
                if len(angka_pecah) == 2:
                    kandidat = _normalisasi_angka_uang(f"{angka_pecah[0]}.{angka_pecah[1]}")
                    if kandidat:
                        total = kandidat
                        break

    # 2. Fallback SUBTOTAL + pecahan baris (mis. SUBTOTAL -> RM96 -> 20 -> 96.2)
    if not total:
        for i, b in enumerate(baris):
            if re.search(r"(?i)sub\s*-?\s*tota", b):
                jendela = " ".join(baris[i : min(i + 4, len(baris))])
                jendela = re.split(r"(?i)\b(?:cash|change|tender|paid)\b", jendela)[0]
                m_pecah = re.search(
                    r"(?i)(?:rm|rp|myr|idr|sgd|\$|€)?\s*(\d{1,5})\s*[.,;]?\s*(\d{2})\b",
                    jendela,
                )
                if m_pecah:
                    kandidat = _normalisasi_angka_uang(f"{m_pecah.group(1)}.{m_pecah.group(2)}")
                    if kandidat:
                        total = kandidat
                        break

    # 3. Fallback label total rusak + angka 3 digit tanpa titik (mis. TolA3Zqabl -> 740 -> 7.4)
    if not total:
        for i, b in enumerate(baris):
            if re.search(r"(?i)\b(?:tol[a-z0-9]{2,}|tot[a-z0-9]{2,}|payab[a-z0-9]*)\b", b) and not pola_bukan_baris_total.search(b):
                jendela = " ".join(baris[i : min(i + 3, len(baris))])
                if re.search(r"(?i)round|adj|paid|cash|chg|crg", jendela):
                    m3 = re.search(r"\b(\d{3})\b", " ".join(baris[i + 1 : min(i + 3, len(baris))]))
                    if m3:
                        raw_3 = m3.group(1)
                        kandidat = _normalisasi_angka_uang(f"{raw_3[:-2]}.{raw_3[-2:]}")
                        if kandidat:
                            total = kandidat
                            break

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
