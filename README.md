# Digitalisasi Dokumen: OCR Struk dan Nota Belanja

Proyek kelompok **Pengolahan Citra Digital 2026** · kelas `ti23pa` · topik **T4**

[![Cek proyek](https://github.com/Prodi-TI-IBIKesatuan/pcd2026-ti23pa-t4/actions/workflows/cek-proyek.yml/badge.svg)](https://github.com/Prodi-TI-IBIKesatuan/pcd2026-ti23pa-t4/actions/workflows/cek-proyek.yml)

**Lingkup kelompok kami:** Menggunakan struk belanja

Meluruskan dan membersihkan foto struk, lalu membaca teks dan mengambil isian penting. Anggota dan perannya ada di [ANGGOTA.yml](ANGGOTA.yml); cara kerja kelompok ada di [PANDUAN.md](PANDUAN.md).

## Notebook

| Notebook | Tahap | Isi | Buka |
| --- | --- | --- | --- |
| `01_dataset_preprocessing.ipynb` | 1 | Statistik dataset, cek anotasi, preprocessing, gambar sebelum–sesudah | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Prodi-TI-IBIKesatuan/pcd2026-ti23pa-t4/blob/main/notebooks/01_dataset_preprocessing.ipynb) |
| `02_metode_klasik.ipynb` | 2 | 2 metode klasik dan metriknya | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Prodi-TI-IBIKesatuan/pcd2026-ti23pa-t4/blob/main/notebooks/02_metode_klasik.ipynb) |
| `03_metode_modern.ipynb` | 3 | Inferensi model pralatih dan metriknya | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/drive/1SZDkh-6iIwtoM1mc24_4n6_6jg2LmPy-?usp=sharing) |
| `04_evaluasi.ipynb` | 4 | Tabel perbandingan, uji ablasi, kasus gagal | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/drive/1IaT5lVFbbj2Pw8h5UZMDSnezx4LMFWUg) |

## Dataset (Tahap 1)

- Jumlah citra: 775
- Foto sendiri: 63 [Adrian 15, daffa 18, dicky 15, febri 15,]
- Sumber data tambahan dan lisensinya: dataset dari hugging face diunduh melalui link: "https://huggingface.co/datasets/naver-clova-ix/cord-v1" license by: "Creative Commons Attribution 4.0 International"
- Langkah preprocessing: crop area dokumen; koreksi perspektif; deskew; grayscale + binarisasi.

Rincian dataset, format anotasi, dan tautan Drive: [data/README.md](data/README.md). Contoh sebelum–sesudah ada di [outputs/figures/](outputs/figures/).

## Hasil (Tahap 2)

| Metode | Jenis | CER | Akurasi isian |
| --- | --- | --- | --- |
| Morfologi + Multi-Template Matching (NCC) | klasik | 0.9406640395587693 | 0.056129032258064517 |
| Chamfer Matching (Distance Transform) | klasik | 0.9352276634287123 | 0.06322580645161291 |
| EasyOCR | modern | 0.4139066323081543 | 0.4019354838709677 |

- **Uji ablasi:** [isi: parameter atau langkah yang diubah, dan pengaruhnya pada metrik]
- **Kasus gagal:** [isi: minimal 3 contoh dan penyebabnya, gambar di outputs/figures/]
- **Kesimpulan:** [isi: metode mana yang terbaik untuk lingkup kami dan mengapa]

## Demo

- Aplikasi: https://huggingface.co/spaces/Dafwan/pcd2026-ti23pa-t4
- Alternatif lewat Colab: [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/drive/1lqH4mpFfL2kCa7alyXJeoG3qlD6wss_6)

Cara memakai Colab:

1. Klik tombol **Open in Colab**.
2. Pilih **Runtime → Run all**.
3. Buka link `gradio.live` yang muncul.

Unggah foto struk, tampilkan dokumen yang sudah diluruskan, teks, tanggal, dan total. Kode aplikasi ada di [app/](app/).

## Sumber dan atribusi

Tuliskan setiap kode, model, dataset, atau bantuan AI yang dipakai beserta sumbernya. Pemakaian tanpa sumber dihitung plagiarisme.

| Yang dipakai | Sumber | Dipakai untuk |
| --- | --- | --- |
| Morfologi + Multi-Template Matching (NCC) | [OpenCV - Morphological Transformations](https://docs.opencv.org/4.x/d9/d61/tutorial_py_morphological_ops.html), [OpenCV - Template Matching](https://docs.opencv.org/4.x/de/da9/tutorial_template_matching.html) | Perbaikan bentuk karakter melalui operasi morfologi dan pengenalan karakter berdasarkan Normalized Cross-Correlation pada metode klasik 1 |
| Chamfer Matching (Distance Transform) | [Borgefors (1988) - Hierarchical Chamfer Matching](https://doi.org/10.1109/34.9107), [OpenCV - Distance Transform](https://docs.opencv.org/4.x/d7/d1b/group__imgproc__misc.html) | Pengenalan karakter berdasarkan perhitungan jarak antara karakter dan template pada metode klasik 2 |
| OpenCV | https://github.com/opencv/opencv (lisensi Apache-2.0, versi 4.5 ke atas) | Pengolahan citra digital dan preprocessing |
| Tesseract OCR (`ind`, `eng`) | https://github.com/tesseract-ocr/tesseract (lisensi Apache-2.0) | Sebagai pembanding dengan EasyOCR pada metode modern |
| Pytesseract | https://github.com/madmaze/pytesseract (lisensi Apache-2.0) | Integrasi Tesseract OCR dengan Python |
| EasyOCR (`id`, `en`) | JaidedAI (https://github.com/JaidedAI/EasyOCR, lisensi Apache-2.0) | Inferensi OCR metode modern di `notebooks/03_metode_modern.ipynb` |
| Dataset SROIE (ICDAR 2019 Competition on Scanned Receipt OCR and Information Extraction) | https://rrc.cvc.uab.es/?ch=13, salinan format FiftyOne di https://huggingface.co/datasets/Voxel51/scanned_receipts | Data uji dan anotasi (nama perusahaan, tanggal, total, teks) untuk evaluasi metode OCR pada notebook evaluasi |
| Struk belanja milik kelompok (Daffa, Dicky, Adrian, Febri) | Foto dan anotasi manual oleh anggota kelompok | Data tambahan berkonteks Indonesia yang digabung dengan SROIE |
| Claude (Anthropic) | https://claude.ai | Bantuan menulis skrip Python untuk mengubah anotasi SROIE ke format CSV kelompok dan menggabungkannya dengan anotasi sendiri |
