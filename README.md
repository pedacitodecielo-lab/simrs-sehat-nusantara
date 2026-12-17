# Simulasi Implementasi SIMRS di RS Sehat Nusantara

> **Simulated implementation / case study.**
> RS Sehat Nusantara adalah rumah sakit fiktif. Semua data pasien di repo ini sintetis (Synthea atau dummy), bukan data pasien asli, dan proyek ini bukan pengalaman kerja di rumah sakit sungguhan.
>
> RS Sehat Nusantara is a fictional hospital. All patient data in this repo is synthetic (Synthea or dummy). This is a simulated project, not work at a real hospital.

## Tentang proyek

Simulasi implementasi SIMRS selama 12 minggu untuk rumah sakit swasta tipe B fiktif (200 tempat tidur, mayoritas pasien BPJS) yang beralih dari pencatatan semi-manual ke rekam medis elektronik. Cakupannya alur rawat jalan, yaitu pendaftaran, poli, farmasi rawat jalan, billing, klaim BPJS, dan integrasi SATUSEHAT.

Repo ini berisi pekerjaan peran **Data Analyst**, yaitu inventaris data, mapping ke FHIR, migrasi data lama, validasi data saat UAT, serta dashboard dan laporan RL. SIMRS yang dipakai adalah [SIMRS Khanza](https://github.com/mas-elkhanza/SIMRS-Khanza) (open-source).

## About

A 12-week simulated SIMRS (hospital information system) rollout for a fictional Type B private hospital moving from paper and Excel to electronic medical records, limited to the outpatient flow. This repo holds the Data Analyst work, covering data inventory, FHIR mapping for SATUSEHAT, legacy data migration, UAT data validation, and post go-live dashboards built on the SIMRS Khanza database.

## Struktur folder

| Folder | Isi |
|---|---|
| `docs/` | Dokumen kerja, misalnya panduan instalasi, data dictionary, mapping FHIR, laporan |
| `sql/` | Query SQL (validasi, KPI, laporan RL) |
| `scripts/` | Skrip Python (data sintetis, cleansing, migrasi, FHIR) |
| `data/legacy/` | Dua file Excel "sistem lama" buatan, dengan masalah data yang disengaja |
| `data/sample/` | Contoh kecil data sintetis. Data lengkap tidak di-commit |

## Status

| Minggu | Fase | Status |
|---|---|---|
| 1-2 | Instalasi Khanza dan data sintetis | Selesai |
| 3-4 | Inventaris data dan peta tabel | Berjalan |
| 5-6 | Data dictionary dan mapping FHIR | Berjalan |
| 7-8 | Master data dan migrasi | Belum |
| 9-10 | Validasi data saat UAT | Belum |
| 11-12 | Dashboard, laporan RL, portfolio | Belum |

## Dokumen

- [Panduan instalasi SIMRS Khanza](docs/panduan-instalasi.md)
- [Data pasien sintetis (Synthea) dan dua file Excel "sistem lama"](docs/data-sintetis.md)
- [Alur pasien uji dari pendaftaran sampai baris di database](docs/alur-pasien-uji.md)
- [Laporan kualitas data sistem lama](docs/laporan-kualitas-data.md)
- [Peta tabel inti Khanza dan ERD](docs/peta-tabel-khanza.md)
- [Kamus data sistem lama dan pemetaan ke Khanza](docs/kamus-data.md)
- [Log pembersihan data](docs/cleansing-log.md)
- [Mapping FHIR R4 dan contoh JSON](docs/mapping-fhir.md)

## Tools

SIMRS Khanza, MariaDB (XAMPP), DBeaver, Python (pandas), Synthea, Google Sheets.
