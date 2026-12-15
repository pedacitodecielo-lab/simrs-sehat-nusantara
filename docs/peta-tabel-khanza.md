# Peta Tabel Inti Khanza (Template 4)

> **Simulated implementation / case study.** RS Sehat Nusantara (rumah sakit fiktif).

Database `sik` berisi 1.229 tabel. Alur rawat jalan di proyek ini memakai sekitar 20 tabel di bawah. Kolom kunci dan relasinya dibaca dari struktur database, dicek pada 15 Desember 2026.

## Diagram relasi

`reg_periksa` adalah pusatnya. Satu baris mewakili satu kunjungan, dan hampir semua tabel lain terhubung lewat `no_rawat`.

```mermaid
erDiagram
    penjab ||--o{ pasien : menjamin
    pasien ||--o{ reg_periksa : berkunjung
    poliklinik ||--o{ reg_periksa : melayani
    spesialis ||--o{ dokter : keahlian
    dokter ||--o{ reg_periksa : memeriksa
    penjab ||--o{ reg_periksa : membayar
    reg_periksa ||--o{ diagnosa_pasien : punya
    penyakit ||--o{ diagnosa_pasien : kode
    reg_periksa ||--o{ rawat_jl_dr : tindakan
    jns_perawatan ||--o{ rawat_jl_dr : tarif
    reg_periksa ||--o{ resep_obat : resep
    resep_obat ||--o{ resep_dokter : rincian
    databarang ||--o{ resep_dokter : obat
    reg_periksa ||--o{ billing : tagihan
    reg_periksa ||--o| nota_jalan : nota
    reg_periksa ||--o{ detail_nota_jalan : dibayar
    reg_periksa ||--o| piutang_pasien : piutang

    pasien {
        varchar no_rkm_medis PK
        varchar nm_pasien
        varchar no_ktp
        date tgl_lahir
        char kd_pj FK
    }
    reg_periksa {
        varchar no_rawat PK
        date tgl_registrasi
        varchar no_rkm_medis FK
        char kd_poli FK
        varchar kd_dokter FK
        char kd_pj FK
        enum status_bayar
    }
    diagnosa_pasien {
        varchar no_rawat PK
        varchar kd_penyakit PK
        enum status PK
        tinyint prioritas
    }
    resep_obat {
        varchar no_resep PK
        varchar no_rawat FK
    }
    piutang_pasien {
        varchar no_rawat PK
        double sisapiutang
        enum status
    }
```

## Daftar tabel

| Tabel | Isi | Kolom kunci | Relasi ke tabel lain | Dipakai di alur |
|---|---|---|---|---|
| `pasien` | Identitas pasien | `no_rkm_medis` | `kd_pj` ke `penjab` | Pendaftaran |
| `penjab` | Penjamin, misalnya UMUM (`A09`) dan BPJS (`BPJ`) | `kd_pj` | | Pendaftaran, billing |
| `reg_periksa` | Satu baris per kunjungan | `no_rawat` | `no_rkm_medis` ke `pasien`, `kd_poli` ke `poliklinik`, `kd_dokter` ke `dokter`, `kd_pj` ke `penjab` | Pendaftaran |
| `poliklinik` | Daftar poli dan biaya registrasi | `kd_poli` | | Pendaftaran |
| `dokter` | Daftar dokter | `kd_dokter` | `kd_sps` ke `spesialis` | Pendaftaran, poli |
| `pemeriksaan_ralan` | Keluhan, tanda vital, dan catatan pemeriksaan | `no_rawat`, `tgl_perawatan`, `jam_rawat` | `no_rawat` ke `reg_periksa` | Poli |
| `diagnosa_pasien` | Diagnosis per kunjungan | `no_rawat`, `kd_penyakit`, `status` | `no_rawat` ke `reg_periksa`, `kd_penyakit` ke `penyakit` | Poli |
| `penyakit` | Daftar kode ICD-10 (40.802 baris) | `kd_penyakit` | | Poli |
| `rawat_jl_dr` | Tindakan dokter dan biayanya | `no_rawat`, `kd_jenis_prw`, `kd_dokter`, tanggal, jam | `no_rawat` ke `reg_periksa`, `kd_jenis_prw` ke `jns_perawatan` | Poli |
| `jns_perawatan` | Daftar tindakan dan tarif | `kd_jenis_prw` | `kd_poli`, `kd_pj` | Poli |
| `resep_obat` | Kepala resep | `no_resep` | `no_rawat` ke `reg_periksa`, `kd_dokter` ke `dokter` | Farmasi |
| `resep_dokter` | Obat di dalam resep | `no_resep` + `kode_brng` (tanpa primary key) | `no_resep` ke `resep_obat`, `kode_brng` ke `databarang` | Farmasi |
| `detail_pemberian_obat` | Obat yang benar-benar diserahkan | `no_rawat`, `kode_brng`, tanggal, jam, batch, faktur | `no_rawat` ke `reg_periksa`, `kode_brng` ke `databarang` | Farmasi |
| `databarang` | Daftar obat dan harga | `kode_brng` | | Farmasi |
| `billing` | Baris-baris tagihan | Tanpa primary key | `no_rawat` ke `reg_periksa` | Billing |
| `nota_jalan` | Nomor nota | `no_rawat` | `no_rawat` ke `reg_periksa` | Billing |
| `detail_nota_jalan` | Uang yang diterima per cara bayar | `no_rawat`, `nama_bayar` | `no_rawat` ke `reg_periksa` | Billing |
| `piutang_pasien` | Tagihan yang belum dibayar | `no_rawat` | `no_rawat` ke `reg_periksa`, `no_rkm_medis` ke `pasien` | Billing |
| `detail_piutang_pasien` | Piutang per penjamin | `no_rawat`, `nama_bayar` | `kd_pj` ke `penjab` | Billing |
| `bridging_sep` | Surat Eligibilitas Peserta BPJS | `no_sep` | `no_rawat` ke `reg_periksa` | Klaim BPJS |

## Data lama masuk ke mana

| Kolom Excel | Tujuan di Khanza | Catatan |
|---|---|---|
| No RM | `pasien.no_rkm_medis` | Digabung dulu kalau pasien ganda. Cek juga bentrok dengan nomor yang sudah dipakai di Khanza |
| Nama Pasien | `pasien.nm_pasien` | Maksimal 40 karakter |
| NIK | `pasien.no_ktp` | Khanza tidak menolak NIK yang sama, jadi duplikat harus dicegah saat migrasi |
| Jenis Kelamin | `pasien.jk` | Hanya menerima L atau P |
| Tanggal Lahir | `pasien.tgl_lahir` | Tipe `date` |
| Penjamin | `pasien.kd_pj`, `reg_periksa.kd_pj` | `BPJ` atau `A09` |
| No Kartu BPJS | `pasien.no_peserta` | |
| Tanggal Kunjungan | `reg_periksa.tgl_registrasi` | |
| Poli | `reg_periksa.kd_poli` | Pilih satu kode per poli, lihat di bawah |
| Dokter | `reg_periksa.kd_dokter` | Dokter sistem lama belum ada di master Khanza |
| Keterangan | `diagnosa_pasien.kd_penyakit` | Harus dikodekan ke ICD-10 dulu |

## Yang perlu diperhatikan

- **No RM lama bentrok dengan Khanza.** 21 dari 23 No RM yang sudah dipakai di database bawaan Khanza juga dipakai di register lama, untuk orang yang berbeda. Sebelum migrasi, data contoh bawaan perlu dikosongkan di salinan database, atau No RM lama diberi nomor baru.
- **Poli punya kode ganda di data bawaan.** Penyakit Dalam ada dua (`INT`, `U0003`), Anak dua (`ANA`, `U0002`), Kandungan dua (`OBG`, `U0001`), dan Umum dua (`UMU`, `U0009`). Satu kode per poli perlu diputuskan sebelum migrasi.
- **Form pasien Khanza butuh data yang tidak ada di Excel lama**, misalnya nama ibu (`nm_ibu`), kelurahan, kecamatan, dan penanggung jawab. Nilai pengganti sementara perlu disepakati.
- **`status_bayar` bukan tanda uang diterima.** Lihat [alur pasien uji](alur-pasien-uji.md).
- **Diagnosis sering kosong.** Di data contoh Khanza, 95 dari 157 kunjungan rawat jalan tidak punya diagnosis. Kelengkapannya perlu dipantau setelah go-live.

## Contoh mencari data

Pertanyaan "apa diagnosis pasien kunjungan kemarin" dijawab dari `reg_periksa` (kunjungan), `diagnosa_pasien` (kode), dan `penyakit` (nama). Query lengkapnya ada di [`sql/02_diagnosis_kunjungan.sql`](../sql/02_diagnosis_kunjungan.sql).
