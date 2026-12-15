# Data Pasien Sintetis (Synthea)

> **Simulated implementation / case study.** Semua data di proyek ini sintetis, dibuat dengan [Synthea](https://github.com/synthetichealth/synthea). Tidak ada data pasien asli.

## Cara membuat ulang

Synthea build `0857400` (25 Nov 2026), Java 25. Dijalankan dari folder tempat `synthea-with-dependencies.jar` disimpan:

```
java -jar synthea-with-dependencies.jar -p 500 -s 42 ^
  --exporter.baseDirectory=<repo>/data/synthea/ ^
  --exporter.csv.export=true ^
  --exporter.fhir.export=false ^
  --exporter.hospital.fhir.export=false ^
  --exporter.practitioner.fhir.export=false
```

- `-p 500` artinya 500 pasien yang **masih hidup**. Synthea juga menyimpan pasien yang meninggal selama simulasi, jadi total pasien lebih dari 500.
- `-s 42` adalah seed. Dengan seed yang sama, hasilnya selalu sama.
- Ekspor FHIR dimatikan karena yang dibutuhkan di minggu 1-2 hanya CSV. Contoh JSON FHIR dibuat sendiri di minggu 5-6.
- Waktu proses sekitar 37 detik. Hasilnya 464 MB di `data/synthea/csv/`. Folder ini tidak di-commit (lihat `.gitignore`).

## Hasil (15 Des 2026)

| File | Baris | Keterangan |
|---|---:|---|
| `patients.csv` | 562 | 500 hidup, 62 meninggal |
| `encounters.csv` | 36.732 | Kunjungan, tahun 1925 sampai 2026 |
| `conditions.csv` | 20.084 | Diagnosis |
| `medications.csv` | 31.499 | Obat |
| `procedures.csv` | 94.289 | Tindakan |
| `observations.csv` | 446.852 | Hasil pemeriksaan dan tanda vital |
| `providers.csv` | 657 | Tenaga kesehatan |
| `organizations.csv` | 657 | Fasilitas kesehatan |
| `payers.csv` | 10 | Penjamin biaya |

Jenis kunjungan di `encounters.csv`: ambulatory 22.078, wellness 6.759, outpatient 4.100, emergency 1.482, urgentcare 1.438, inpatient 553, lainnya 322. Cakupan proyek hanya rawat jalan, jadi yang relevan terutama ambulatory, outpatient, dan wellness.

## Data "sistem lama" (Excel)

RS Sehat Nusantara digambarkan masih semi-manual. Untuk meniru kondisi itu, data Synthea diubah menjadi dua file Excel di `data/legacy/` dengan skrip [`scripts/01_buat_data_sistem_lama.py`](../scripts/01_buat_data_sistem_lama.py).

```
pip install -r requirements.txt
python scripts/01_buat_data_sistem_lama.py
```

| File | Isi |
|---|---|
| `register_pasien_lama.xlsx` | Register pasien, 532 baris (497 pasien unik) |
| `kunjungan_rawat_jalan_lama.xlsx` | Kunjungan rawat jalan 15 Des 2024 sampai 15 Des 2026, 4.261 baris |
| `kunci_masalah.json` | Jumlah setiap masalah yang disisipkan, daftar pasien ganda, dan pemetaan ID Synthea ke No RM |

Cuplikan `register_pasien_lama.xlsx`. NIK kosong, format tanggal lahir, kode jenis kelamin, format No HP, dan nama penjamin terlihat tidak seragam:

![Cuplikan register pasien lama](img/08-excel-register.png)

Cuplikan `kunjungan_rawat_jalan_lama.xlsx`. Format tanggal, ejaan nama, dan nama poli terlihat tidak seragam:

![Cuplikan kunjungan rawat jalan lama](img/09-excel-kunjungan.png)

Penyesuaian ke konteks Indonesia:
- Nama Indonesia acak sesuai jenis kelamin, menggantikan nama gaya AS dari Synthea.
- NIK 16 digit dengan kode wilayah Kota Bogor dan tanggal lahir (perempuan ditambah 40 pada tanggal), alamat fiktif di Kota Bogor.
- Penjamin BPJS sekitar 70% dan Umum sekitar 30%, sesuai brief (mayoritas pasien JKN).
- Poli ditentukan dari jenis kunjungan dan umur pasien (Umum, Anak, Penyakit Dalam, Kebidanan dan Kandungan, Gigi). Nama dokter fiktif.
- Hanya kunjungan rawat jalan (ambulatory, outpatient, wellness) selama 2 tahun terakhir.

Jenis masalah yang sengaja disisipkan:
- **Register:** NIK kosong, NIK tersimpan sebagai angka (di Excel tampil seperti 3,27E+15), pasien terdaftar dua kali dengan No RM baru dan ejaan nama berbeda, format tanggal lahir campur (termasuk sebagian format bulan/hari), kode jenis kelamin dan nama penjamin tidak seragam, pasien BPJS tanpa nomor kartu, format No HP tidak seragam.
- **Kunjungan:** nama pasien diketik ulang dengan ejaan, huruf besar, atau spasi berbeda, No RM kosong, nama poli tidak seragam, format tanggal campur, baris tersimpan dua kali, dan kunjungan yang memakai No RM pasien ganda.

Jumlah persis tiap masalah ada di `kunci_masalah.json`. File itu sebaiknya baru dibuka setelah data quality report minggu 3-4 selesai, untuk mengecek apakah semua masalah berhasil ditemukan.

Ada juga pasien berbeda yang kebetulan bernama sama (40 pasien). Ini disengaja, karena pasien ganda tidak boleh digabung hanya berdasarkan kemiripan nama.

## Batasan

- Kolom `Keterangan` di file kunjungan adalah terjemahan bebas dari deskripsi Synthea (78 istilah, lihat [`scripts/terjemahan_keterangan.csv`](../scripts/terjemahan_keterangan.csv)), bukan kode diagnosis. Koding ICD-10 baru dibuat di sistem baru (TO-BE).
- Volumenya jauh lebih kecil dari rumah sakit tipe B sungguhan, yang melayani puluhan ribu pasien per tahun.
- Data Synthea memakai pola penyakit penduduk Amerika Serikat, jadi tidak mewakili pola penyakit di Indonesia.
