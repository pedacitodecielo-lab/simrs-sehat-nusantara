# Alur Pasien Uji, dari Pendaftaran sampai Baris di Database

> **Simulated implementation / case study.** RS Sehat Nusantara adalah rumah sakit fiktif. Pasien di dokumen ini data uji buatan, bukan pasien asli.

**Tanggal:** 15 Des 2026
**Pasien uji:** PASIEN UJI SATU, No RM `000066`, penjamin UMUM
**No rawat:** `2026/12/15/000002`
**Query:** [`sql/01_jejak_pasien_uji.sql`](../sql/01_jejak_pasien_uji.sql)

Tujuannya mengenali tabel mana yang terisi di setiap langkah layanan rawat jalan. Hasilnya dipakai untuk peta tabel di minggu 3-4.

## Flowchart

```mermaid
flowchart TD
    A([Pasien datang]) --> B{Sudah punya<br/>No RM?}
    B -- Belum --> C[Isi form Pasien]
    B -- Sudah --> D[Registrasi kunjungan]
    C --> D
    D --> E[Dokter memeriksa,<br/>input tindakan]
    E --> F[Billing]
    F --> G{Penjamin?}
    G -- Umum --> H[Terima pembayaran<br/>tunai, transfer, QRIS]
    G -- BPJS --> I[Dicatat sebagai piutang]
    H --> J[Cari barisnya di DBeaver]
    I --> J
    J --> K{Nilai sama dengan<br/>layar Khanza?}
    K -- Ya --> L([Alur terbukti])
    K -- Tidak --> M[Telusuri lagi]
    M --> J

    C -.-> T1[(pasien)]
    D -.-> T2[(reg_periksa)]
    E -.-> T3[(rawat_jl_dr)]
    F -.-> T4[(billing,<br/>nota_jalan, jurnal)]
    H -.-> T5[(detail_nota_jalan)]
    I -.-> T6[(piutang_pasien)]
```

Kotak adalah langkah di aplikasi, belah ketupat adalah keputusan, dan tabung adalah tabel yang terisi.

## Langkah di Khanza dan tabel yang terisi

| No | Langkah di Khanza | Menu | Tabel yang terisi | Hasil |
|---|---|---|---|---|
| 1 | Daftarkan pasien baru | Registrasi > ikon klip di No.Rekam Medik > Input Pasien | `pasien` | No RM `000066` |
| 2 | Daftarkan kunjungan ke dr. Aisyah, Poliklinik Penyakit Dalam | Registrasi | `reg_periksa` | No rawat `2026/12/15/000002`, biaya registrasi Rp10.000 |
| 3 | Input tindakan dokter `D005` Periksa Poliklinik Penyakit Dalam | Rawat Jalan > klik kanan pasien > Tindakan & Pemeriksaan > Data Tindakan Rawat Jalan | `rawat_jl_dr` | Rp150.000 |
| 4 | Ubah status menjadi sudah diperiksa | Pertanyaan yang muncul saat jendela tindakan ditutup | `reg_periksa.stts` | `Belum` menjadi `Sudah` |
| 5 | Simpan tagihan dan bayar tunai | Rawat Jalan > klik kanan pasien > Billing/Pembayaran Pasien > Billing Total | `billing`, `nota_jalan`, `detail_nota_jalan`, `jurnal`, `detailjurnal` | Rp160.000 lunas, nota `2026/12/15/RJ0002` |

### 1. Daftarkan pasien

![Form pasien terisi data uji](img/01-form-pasien.png)

### 2. Daftarkan kunjungan

![Form registrasi kunjungan](img/02-registrasi.png)

### 3. Input tindakan dokter

![Tindakan D005 dipilih](img/03-tindakan-dokter.png)

### 4. Tagihan dan pembayaran

![Data tagihan](img/04-data-tagihan.png)

![Pembayaran tunai 160.000](img/05-pembayaran.png)

## Mencari barisnya di DBeaver

### Baris pasien

```sql
SELECT no_rkm_medis, nm_pasien, no_ktp, jk, tgl_lahir, alamat, kd_pj, tgl_daftar
FROM pasien
WHERE nm_pasien LIKE 'PASIEN UJI%';
```

![Baris pasien di DBeaver](img/06-dbeaver-pasien.png)

Isi form sama dengan isi tabel. Khanza menyimpan penjamin sebagai kode (`A09`), sedangkan namanya (UMUM) ada di tabel `penjab`.

### Jejak kunjungan sampai pembayaran

![Jejak kunjungan di DBeaver](img/07-dbeaver-jejak.png)

Kolom terakhir query, `besar_bayar`, berada di luar tangkapan layar. Nilainya 160.000.

### Pencocokan layar dengan database

| Yang dicek | Layar Khanza | Database | Cocok |
|---|---:|---:|---|
| Biaya registrasi | 10.000 | `reg_periksa.biaya_reg` 10.000 | Ya |
| Tindakan D005 | 150.000 | `rawat_jl_dr.biaya_rawat` 150.000 | Ya |
| Total tagihan | 160.000 | `SUM(billing.totalbiaya)` 160.000 | Ya |
| Bayar Cash | 160.000 | `detail_nota_jalan.besar_bayar` 160.000 | Ya |
| Jurnal | tidak ditampilkan | debet dan kredit seimbang di dua jurnal | Ya |

## Temuan untuk Data Analyst

### "Sudah Bayar" tidak selalu berarti uang sudah diterima

Dua pasien uji dibandingkan pada hari yang sama, satu UMUM dan satu BPJS.

| No rawat | Penjamin | `status_bayar` | Tagihan | Uang diterima | Sisa piutang |
|---|---|---|---:|---:|---:|
| 2026/12/15/000001 | BPJS | Sudah Bayar | 150.000 | 0 | 150.000 |
| 2026/12/15/000002 | UMUM | Sudah Bayar | 160.000 | 160.000 | 0 |

Kalau pendapatan dihitung dari `status_bayar`, hasilnya 310.000. Uang yang benar-benar diterima baru 160.000. KPI pendapatan perlu dipisah menjadi tagihan, uang diterima dari `detail_nota_jalan`, dan piutang dari `piutang_pasien`.

### Poli Penyakit Dalam ada dua di master data

| `kd_poli` | `nm_poli` | Biaya registrasi |
|---|---|---:|
| `INT` | INT Poli Penyakit Dalam | 0 |
| `U0003` | Poliklinik Penyakit Dalam | 10.000 |

Keduanya aktif di data bawaan Khanza. Laporan kunjungan per poli akan terpecah dan biaya registrasinya berbeda kalau petugas memilih kode yang berbeda. Poli yang dipakai perlu diputuskan sebelum master data disusun di minggu 7-8.

## Catatan

- Nota kosong atau total Rp0 berarti tindakan belum diinput atau belum disimpan di langkah 3.
- Form pasien menerima NIK karangan ini tanpa peringatan. Validasi NIK perlu dibahas saat menyusun data dictionary di minggu 5-6.
- Tidak ada tabel Khanza yang diubah lewat SQL. Semua baris masuk lewat aplikasi, dan query di atas hanya membaca.
