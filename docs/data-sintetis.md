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
| `register_pasien_lama.xlsx` | Register pasien, 531 baris (496 pasien unik) |
| `kunjungan_rawat_jalan_lama.xlsx` | Kunjungan rawat jalan 15 Des 2024 sampai 15 Des 2026, 4.257 baris |
| `kunci_masalah.json` | Jumlah setiap masalah yang disisipkan, daftar pasien ganda, dan pemetaan ID Synthea ke No RM |

### Dari 562 pasien Synthea ke 531 baris register

Angka di Excel lebih kecil dari hasil Synthea karena dua penyaring, lalu bertambah sedikit karena masalah yang sengaja disisipkan.

| Langkah | Pasien | Kunjungan |
|---|---:|---:|
| Hasil Synthea | 562 | 36.732 |
| Hanya kelas rawat jalan (ambulatory, outpatient, wellness), karena rawat inap dan IGD di luar cakupan | | 32.937 |
| Hanya 15 Des 2024 sampai 15 Des 2026, tanggal dihitung dalam WIB | | 4.225 |
| Buang pencatatan surat kematian (`Death Certification`), karena itu bukan pasien berobat | | 4.219 |
| Pasien yang punya minimal satu kunjungan tersisa | 496 | |
| Ditambah 35 pasien yang sengaja didaftarkan dua kali dengan No RM baru | 531 baris | |
| Ditambah 38 baris kunjungan yang sengaja tersimpan dua kali | | 4.257 baris |

Dari 66 pasien yang tidak masuk, 57 sudah meninggal sebelum periode itu (atau di periode itu hanya punya catatan surat kematian), dan 9 masih hidup tetapi tidak berobat jalan dalam 2 tahun terakhir. Lima pasien yang meninggal di tengah periode tetap ada di register, karena mereka berobat sebelum meninggal.

Skrip berhenti dengan error kalau data hasil olahannya tidak masuk akal. Yang diperiksa:
- setiap kunjungan berada di antara tanggal lahir dan tanggal wafat pasien,
- tanggal daftar tidak sebelum tanggal lahir dan tidak setelah kunjungan,
- poli kebidanan hanya untuk perempuan, poli anak hanya untuk umur di bawah 18 tahun,
- No RM di register unik, NIK 16 digit, dan setiap No RM di kunjungan ada di register.

Pemeriksaan ini ditambahkan pada 18 Des 2026, setelah ditemukan tiga kesalahan di versi pertama. Ada 6 catatan surat kematian yang ikut menjadi kunjungan setelah pasien wafat, 5 kunjungan bayi yang jatuh sehari sebelum lahir karena jam Synthea dibaca dalam UTC, dan 18 pasien yang tanggal daftarnya sebelum tanggal lahir. Setelah diperbaiki, data dibuat ulang dan semua angka di dokumen lain ikut diperbarui.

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

Jumlah persis tiap masalah ada di `kunci_masalah.json`. File itu dipakai untuk mengecek hasil skrip [`02_profil_kualitas_data.py`](../scripts/02_profil_kualitas_data.py).

Ada juga pasien berbeda yang kebetulan bernama sama (42 pasien). Ini disengaja, karena pasien ganda tidak boleh digabung hanya berdasarkan kemiripan nama.

## Batasan

- Kolom `Keterangan` di file kunjungan adalah terjemahan bebas dari deskripsi Synthea (78 istilah, lihat [`scripts/terjemahan_keterangan.csv`](../scripts/terjemahan_keterangan.csv)), bukan kode diagnosis. Koding ICD-10 baru dibuat di sistem baru (TO-BE).
