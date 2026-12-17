# Digitalisasi Dokumen: OCR Struk dan Nota Belanja

Proyek kelompok **Pengolahan Citra Digital 2026** · kelas `ti23pa` · topik **T4**

[![Cek proyek](https://github.com/Prodi-TI-IBIKesatuan/pcd2026-ti23pa-t4/actions/workflows/cek-proyek.yml/badge.svg)](https://github.com/Prodi-TI-IBIKesatuan/pcd2026-ti23pa-t4/actions/workflows/cek-proyek.yml)

**Lingkup kelompok kami:** Menggunakan struk minimarket

Meluruskan dan membersihkan foto struk, lalu membaca teks dan mengambil isian penting. Anggota dan perannya ada di [ANGGOTA.yml](ANGGOTA.yml); cara kerja kelompok ada di [PANDUAN.md](PANDUAN.md).

## Notebook

| Notebook | Tahap | Isi | Buka |
| --- | --- | --- | --- |
| `01_dataset_preprocessing.ipynb` | 1 | Statistik dataset, cek anotasi, preprocessing, gambar sebelum–sesudah | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Prodi-TI-IBIKesatuan/pcd2026-ti23pa-t4/blob/main/notebooks/01_dataset_preprocessing.ipynb) |
| `02_metode_klasik.ipynb` | 2 | 2 metode klasik dan metriknya | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Prodi-TI-IBIKesatuan/pcd2026-ti23pa-t4/blob/main/notebooks/02_metode_klasik.ipynb) |
| `03_metode_modern.ipynb` | 3 | Inferensi model pralatih dan metriknya | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Prodi-TI-IBIKesatuan/pcd2026-ti23pa-t4/blob/main/notebooks/03_metode_modern.ipynb) |
| `04_evaluasi.ipynb` | 4 | Tabel perbandingan, uji ablasi, kasus gagal | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Prodi-TI-IBIKesatuan/pcd2026-ti23pa-t4/blob/main/notebooks/04_evaluasi.ipynb) |

## Dataset (Tahap 1)

- Jumlah citra: 265
- Foto sendiri: 64 [Adrian 15, daffa 18, dicky 15, febri 16,]
- Sumber data tambahan dan lisensinya: dataset dari hugging face diunduh melalui link: "https://huggingface.co/datasets/naver-clova-ix/cord-v1" license by: "Creative Commons Attribution 4.0 International"
- Langkah preprocessing: crop area dokumen; koreksi perspektif; deskew; grayscale + binarisasi.

Rincian dataset, format anotasi, dan tautan Drive: [data/README.md](data/README.md). Contoh sebelum–sesudah ada di [outputs/figures/](outputs/figures/).

## Hasil (Tahap 2)

| Metode | Jenis | CER | Akurasi isian |
| --- | --- | --- | --- |
| Homografi + Tesseract | klasik | 9.007951017180527 | 0.035849056603773584 |
| Deskew + Tesseract | klasik | 8.475729973838462 | 0.045283018867924525 |
| EasyOCR | modern | 6.449798890265621 | 0.020754716981132074 |

- **Uji ablasi:** [isi: parameter atau langkah yang diubah, dan pengaruhnya pada metrik]
- **Kasus gagal:** [isi: minimal 3 contoh dan penyebabnya, gambar di outputs/figures/]
- **Kesimpulan:** [isi: metode mana yang terbaik untuk lingkup kami dan mengapa]

## Demo

Aplikasi: [isi: tautan https://huggingface.co/spaces/...]

Unggah foto struk, tampilkan dokumen yang sudah diluruskan, teks, tanggal, dan total. Kode aplikasi ada di [app/](app/).

## Sumber dan atribusi

Tuliskan setiap kode, model, dataset, atau bantuan AI yang dipakai beserta sumbernya. Pemakaian tanpa sumber dihitung plagiarisme.

| Yang dipakai | Sumber | Dipakai untuk |
| --- | --- | --- |
| Homografi | OpenCV (https://docs.opencv.org/4.x/da/d54/group__imgproc__transform.html) | Koreksi perspektif dokumen pada metode klasik 1 |
| Deskew | OpenCV (https://docs.opencv.org/4.x/) | Koreksi kemiringan teks pada metode klasik 2 |
| OpenCV | https://github.com/opencv/opencv (lisensi Apache-2.0, versi 4.5 ke atas) | Pengolahan citra digital dan preprocessing |
| Tesseract OCR (`ind`, `eng`) | https://github.com/tesseract-ocr/tesseract (lisensi Apache-2.0) | Pengenalan teks pada metode klasik di `notebooks/02_metode_klasik.ipynb` |
| Pytesseract | https://github.com/madmaze/pytesseract (lisensi Apache-2.0) | Integrasi Tesseract OCR dengan Python |
| EasyOCR (`id`, `en`) | JaidedAI (https://github.com/JaidedAI/EasyOCR, lisensi Apache-2.0) | Inferensi OCR metode modern di `notebooks/03_metode_modern.ipynb` |
