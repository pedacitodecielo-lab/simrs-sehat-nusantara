# Cleansing Log (Template 8)

> **Simulated implementation / case study.** RS Sehat Nusantara (rumah sakit fiktif). Semua data sintetis.

File ini ditulis ulang oleh [`scripts/03_bersihkan_data.py`](../scripts/03_bersihkan_data.py), jadi angkanya selalu sama dengan hasil skripnya.

**Tanggal aturan:** 17 Desember 2026 · **Sumber:** dua file di `data/legacy/` (tidak diubah) · **Hasil:** `data/clean/` (tidak di-commit, dibuat ulang oleh skrip)

Jumlah baris sebelum dan sesudah sama: register 532, kunjungan 4261. Tidak ada baris yang dibuang atau digabung.

## Aturan yang diterapkan

| ID | Kolom | Aturan | Baris terdampak |
|---|---|---|---:|
| CL-01 | Register, Jenis Kelamin | Disamakan menjadi L atau P (`LK`, `l`, `Laki-laki` menjadi L; `PR`, `p`, `Perempuan` menjadi P) | 49 |
| CL-02 | Register, Penjamin | Disamakan menjadi BPJS atau Umum (`JKN`, `bpjs`, `BPJS Kesehatan` menjadi BPJS; `UMUM`, `umum`, `Pribadi` menjadi Umum). Kode Khanza ditambahkan: BPJ dan A09 | 120 |
| CL-03 | Register, NIK | NIK yang tersimpan sebagai angka diubah menjadi teks 16 digit | 26 |
| CL-04 | Register, No HP | Hanya angka, awalan `62` diubah menjadi `0`. Semua hasil berformat `08` diikuti 8 sampai 11 digit | 209 |
| CL-05 | Register, Tanggal Lahir | Teks diubah menjadi `YYYY-MM-DD`. Dari 104 tanggal yang bisa dibaca lebih dari satu cara, 79 dipastikan lewat digit 7 sampai 12 NIK. Sisanya 25 dikosongkan dan diberi tanda `tgl_lahir_ambigu` | 435 |
| CL-06 | Kunjungan, Tanggal Kunjungan | Teks diubah menjadi `YYYY-MM-DD`. Garis miring dibaca hari/bulan, karena tidak ada angka tengah di atas 12 pada kolom ini. Semua tanggal terbaca dan berada antara 15 Desember 2024 dan 15 Desember 2026 | 822 |
| CL-07 | Kunjungan, Poli | 19 penulisan disamakan menjadi 5 nama poli. Kode poli Khanza belum dipilih, lihat bagian di bawah | 648 |
| CL-08 | Kunjungan, Penjamin | Sama dengan CL-02 | 588 |
| CL-09 | Kunjungan, Nama Pasien (ada No RM) | Diganti dengan nama di register berdasarkan No RM. 438 baris hanya beda spasi atau huruf besar, 189 baris salah ketik | 627 |
| CL-10 | Kunjungan, Nama Pasien (tanpa No RM) | Spasi ganda dihapus dan huruf besar dirapikan. Salah ketik tidak diperbaiki karena tidak ada acuan | 14 |

## Hanya ditandai, belum diubah

Bagian ini butuh keputusan rumah sakit, jadi di Catatan hanya diberi tanda.

| Masalah | Jumlah | Tanda dan alasan |
|---|---:|---|
| Pasien ganda | 35 pasangan, 70 baris register | `pasien_ganda_dengan_<No RM>`. Tidak digabung karena RS yang memutuskan No RM mana yang dipakai |
| NIK kosong | 72 baris | `nik_kosong`. Tidak diisi karena NIK tidak boleh dikarang |
| Tanggal lahir ambigu | 25 baris | `tgl_lahir_ambigu`, kolom tanggal dikosongkan |
| Kunjungan tanpa No RM | 132 baris | `no_rm_kosong`. Kolom `No RM Usulan` terisi untuk 119 baris yang namanya cocok dengan tepat satu pasien, 13 baris belum bisa diusulkan. Usulan belum dipakai sebagai No RM |
| Baris kunjungan kembar | 48 baris | `baris_kembar` pada kemunculan kedua dan seterusnya. Tidak dihapus karena file tidak mencatat jam kunjungan, jadi bisa saja pasien memang datang dua kali |
| Kunjungan memakai No RM pasien ganda | 279 baris | `rm_pasien_ganda` |

## Belum dikerjakan karena butuh keputusan di luar data

- Pemilihan satu kode poli Khanza untuk tiap poli. Data bawaan Khanza punya dua kode untuk Penyakit Dalam, Anak, Kandungan, dan Umum.
- 8 dokter sistem lama belum ada di tabel `dokter` Khanza.
- Kolom Keterangan (78 uraian) belum berkode ICD-10, jadi belum bisa masuk ke `diagnosa_pasien`.
- 21 dari 23 No RM yang sudah dipakai di Khanza juga dipakai di register lama untuk orang berbeda.
- Kolom wajib `pasien` yang tidak ada di Excel (nama ibu, kelurahan, kecamatan, kabupaten, dan lainnya).
