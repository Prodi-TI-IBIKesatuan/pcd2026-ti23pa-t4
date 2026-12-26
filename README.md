# Digitalisasi Dokumen: OCR Struk dan Nota Belanja

Proyek kelompok **Pengolahan Citra Digital 2026** · kelas `ti23pa` · topik **T4**

[![Cek proyek](https://github.com/Prodi-TI-IBIKesatuan/pcd2026-ti23pa-t4/actions/workflows/cek-proyek.yml/badge.svg)](https://github.com/Prodi-TI-IBIKesatuan/pcd2026-ti23pa-t4/actions/workflows/cek-proyek.yml)

**Lingkup kelompok kami:** Menggunakan struk belanja

Meluruskan dan membersihkan foto struk, lalu membaca teks dan mengambil isian penting. Anggota dan perannya ada di [ANGGOTA.yml](ANGGOTA.yml); cara kerja kelompok ada di [PANDUAN.md](PANDUAN.md).

## Notebook

| Notebook | Tahap | Isi | Buka |
| --- | --- | --- | --- |
| `01_dataset_preprocessing.ipynb` | 1 | Statistik dataset, cek anotasi, preprocessing, gambar sebelum–sesudah | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Prodi-TI-IBIKesatuan/pcd2026-ti23pa-t4/blob/t4-Evaluasi_dan_demo--Daffa/notebooks/01_dataset_preprocessing.ipynb) |
| `02_metode_klasik.ipynb` | 2 | 2 metode klasik dan metriknya | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Prodi-TI-IBIKesatuan/pcd2026-ti23pa-t4/blob/t4-Evaluasi_dan_demo--Daffa/notebooks/02_metode_klasik.ipynb) |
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
| EasyOCR | modern | 0.4139066323081543 | 0.5148387096774194 |

- **Uji ablasi:**: Ukuran blok adaptiveThreshold (block_size = 15, 31, 51) pada praproses EasyOCR (775 citra) berpengaruh sangat kecil terhadap metrik: CER tetap di kisaran 0,4148–0,4156 (terbaik di 31: 0,4148) dan akurasi isian di 0,5265–0,5277 (tertinggi di 15: 0,5277), dengan selisih antar-nilai ≤ 0,13%.
- **Kasus gagal:**: Kasus gagal: dari 775 citra (CER rata-rata 0,4156 dan akurasi isian 0,5277; gambar tersimpan di outputs/figures/gagal_<nama>.png), 3 contoh terburuk adalah Daffa-10.jpg (CER 5,11; akurasi isian 0,0; total 274.0, tanggal kosong), Febri-15.jpg (CER 4,76; akurasi isian 0,5; tanggal 2026-11-04, total kosong), dan Struk-Adrian-1.jpg (CER 4,07; akurasi isian 0,0; tanggal dan total kosong), yang umumnya dipicu oleh teks OCR yang sangat rusak/berlebih (CER > 400%), resolusi rendah atau efek adaptiveThreshold yang memutus karakter, serta kegagalan parser menangkap tanggal maupun total.
- **Kesimpulan:**: Kesimpulan: EasyOCR + binarisasi adaptif (metode_terbaik) dengan parser heuristik adalah pilihan terbaik untuk lingkup digitalisasi struk dan nota belanja ini, karena jauh lebih adaptif terhadap variasi font, rotasi, serta noise OCR pada label/mata uang (seperti Tota], Subsotal, CHF, dan prefix S) dibandingkan Tesseract (yang di evaluasi sebelumnya mencatat akurasi isian 0.0 pada contoh terburuk). Untuk konfigurasi praproses, block_size = 31 paling seimbang jika memprioritaskan CER terendah (0,4148), sedangkan block_size = 15 sedikit unggul untuk akurasi isian (0,5277); namun karena selisihnya sangat tipis (≤ 0,13%) dan kegagalan terbesar masih berakar pada resolusi rendah/tata letak terfragmentasi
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
| Claude (Anthropic) | https://claude.ai | Bantuan penulisan kode, termasuk skrip Python untuk mengubah anotasi SROIE ke format CSV kelompok dan menggabungkannya dengan anotasi sendiri |
| ChatGPT (OpenAI) | https://chatgpt.com | Bantuan penulisan kode |
| Gemini (Google) | https://gemini.google.com | Bantuan memperbaiki bug dan memperbarui kode |