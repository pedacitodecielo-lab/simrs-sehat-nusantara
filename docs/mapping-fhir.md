# Mapping FHIR R4 untuk Kunjungan Rawat Jalan

> **Simulated implementation / case study.** RS Sehat Nusantara adalah rumah sakit fiktif. NIK, nama, dan data klinis di contoh adalah data uji buatan.

Satu kunjungan di Khanza diubah menjadi resource FHIR R4 oleh [scripts/04_kunjungan_ke_fhir.py](../scripts/04_kunjungan_ke_fhir.py). Contoh hasilnya ada di [docs/fhir/](fhir/).

## Pemetaan

| Resource FHIR | Elemen | Sumber Khanza | Catatan |
|---|---|---|---|
| Patient | identifier (NIK) | `pasien.no_ktp` | Sistem `https://fhir.kemkes.go.id/id/nik`. Tidak dibuat kalau NIK kosong |
| Patient | identifier (No RM) | `pasien.no_rkm_medis` | Sistem lokal rumah sakit |
| Patient | name | `pasien.nm_pasien` | |
| Patient | gender | `pasien.jk` | L menjadi male, P menjadi female |
| Patient | birthDate | `pasien.tgl_lahir` | |
| Patient | address, telecom | `pasien.alamat`, `pasien.no_tlp` | Alamat sebagai teks. Telepon bernilai `-` atau `0` dilewati |
| Encounter | identifier | `reg_periksa.no_rawat` | |
| Encounter | status | `reg_periksa.stts` | Belum menjadi arrived, Sudah menjadi finished, Batal menjadi cancelled. Status lain (Dirujuk, Dirawat, dan seterusnya) ditolak sampai dipetakan |
| Encounter | class | `reg_periksa.status_lanjut` | Ralan menjadi AMB. Rawat inap belum dipetakan |
| Encounter | period.start | `tgl_registrasi` dan `jam_reg` | Zona waktu +07:00 |
| Encounter | participant, location | `dokter.nm_dokter`, `poliklinik.nm_poli` | Hanya nama, belum referensi ke Practitioner dan Location |
| Condition | code | `diagnosa_pasien.kd_penyakit` | Sistem ICD-10, kategori encounter-diagnosis |
| Observation | tanda vital | `pemeriksaan_ralan` | Suhu 8310-5, nadi 8867-4, respirasi 9279-1, tinggi 8302-2, berat 29463-7, SpO2 59408-5, tensi 85354-9 dengan komponen 8480-6 dan 8462-4. Satuan UCUM |

Id resource dibuat dari UUID tetap berdasarkan kunci Khanza, jadi menjalankan skrip dua kali menghasilkan id yang sama.

## Cara menjalankan

```
python scripts/04_kunjungan_ke_fhir.py --uji
python scripts/04_kunjungan_ke_fhir.py 2026/12/15/000002
python scripts/04_kunjungan_ke_fhir.py 2026/12/15/000002 --contoh --simpan
python scripts/04_kunjungan_ke_fhir.py 2026/12/15/000002 --contoh --validasi
```

Skrip hanya membaca database. Pasien uji belum punya diagnosis dan pemeriksaan, jadi opsi `--contoh` menambahkan satu diagnosis (I10) dan satu set tanda vital buatan supaya Condition dan Observation ikut terbentuk. Kata sandi database tidak ditulis di skrip, dibaca dari variabel lingkungan `KHANZA_DB_PASSWORD`.

## Hasil validasi

Sepuluh resource dikirim ke endpoint `$validate` server publik HAPI (`https://hapi.fhir.org/baseR4`), yang memeriksa tanpa menyimpan data. Hasilnya nol fatal.

| Temuan | Arti |
|---|---|
| Error "Unable to resolve resource" pada Encounter, Condition, Observation | Tiap resource dikirim sendirian, jadi Patient dan Encounter yang dirujuk belum ada di server. Ini bukan salah isi |
| Warning "CodeSystem is unknown" untuk LOINC dan ICD-10 | Server uji tidak memuat terminologi itu, kodenya tidak dinilai |
| Warning narrative dan performer | Anjuran praktik baik, bukan aturan wajib |

## Batasan

- Belum mengikuti profil SATUSEHAT. Identitas organisasi, lokasi, nomor IHS pasien dan dokter belum dipetakan.
- Hanya kunjungan rawat jalan. Rawat inap, resep, dan tindakan belum dipetakan.
- Kunci pemetaan menunggu user stories dan keputusan dari Business Analyst.
