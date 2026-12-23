# Data

Dataset lengkap **tidak** disimpan di repo ini. Repo hanya berisi `sample/` (≤ 20 gambar yang sudah disensor) untuk contoh dan demo.

## Ringkasan

- Tautan folder Google Drive (akses terbatas): [isi: https://drive.google.com/drive/folders/1DVjGAXkNa1gbY9DhYB-gimy0eEhhkYLL]
- Jumlah citra: 775 (Dataset huggingface 712 + Foto sendiri 63)
- Foto sendiri per anggota: 63 [Adrian 15, daffa 18, dicky 15, febri 15]
- Sumber data tambahan dan lisensinya: [Hugging Face datasets by Voxel51/scanned_receipts (salinan dataset ICDAR 2019 SROIE), "https://huggingface.co/datasets/Voxel51/scanned_receipts", lisensi CC BY 4.0]
- Jumlah baris anotasi: 775
- Cara pengambilan foto (perangkat, waktu, lokasi umum): Diambil menggunakan kamera smartphone
- 12 Foto gambar sebelum-sesudah di figures

## Anotasi

Transkrip teks lengkap dan isian tanggal serta total.

Simpan sebagai `anotasi.csv` di folder Drive, satu baris per citra (atau per pasangan), dengan kolom persis seperti [format_anotasi.csv](format_anotasi.csv). Baris contoh di berkas itu fiktif.

## Etika dan privasi

Sensor nomor kartu, nama, dan nomor telepon pada struk sebelum diunggah ke data/sample. Jangan menulis NIM, nama orang lain, atau data pribadi lain di repo ini.
