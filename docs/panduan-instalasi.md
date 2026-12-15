# Panduan Instalasi SIMRS Khanza (Template 1)

> **Simulated implementation / case study.** RS Sehat Nusantara adalah rumah sakit fiktif.

**Versi Khanza:** build Windows dari Google Drive resmi Khanza, `khanza.jar` per 13 Des 2026 (rilis GitHub terakhir V2026.04.01)
**Sistem operasi:** Windows 11 Home, build 26300
**Tanggal:** 14-15 Des 2026
**Status:** draf, semua langkah sudah dijalankan

## Ringkasan

SIMRS Khanza butuh tiga komponen, yaitu database MariaDB/MySQL (lewat XAMPP), Java untuk menjalankan aplikasi desktop `khanza.jar`, dan Apache untuk fitur web di folder `webapps`. Urutannya unduh build, siapkan database, lalu jalankan aplikasi.

## Langkah

| Langkah | Perintah / tindakan | Hasil yang diharapkan | Error yang muncul | Cara mengatasi |
|---|---|---|---|---|
| 1 | Buka repo resmi `github.com/mas-elkhanza/SIMRS-Khanza` dan baca `README.TXT` | Dapat tautan Google Drive resmi untuk build siap pakai | Repo GitHub hanya berisi kode sumber (proyek NetBeans), tidak ada `khanza.jar` yang bisa langsung dijalankan | Pakai build siap pakai dari Google Drive resmi (tautannya ada di `README.TXT`), bukan repo GitHub |
| 2 | Di Google Drive buka folder `Sofware SIMRSKhanza` > `KhanzaHMSWindows`, klik **Download semua** | Satu file zip masuk ke folder Downloads (sekitar 890 MB) | Proses "Membuat 1 file zip" sekitar 35 menit dan terlihat seperti macet | Tunggu sampai selesai, jangan klik ulang. Zip baru turun setelah proses di Google Drive selesai |
| 3 | Ekstrak zip ke folder kerja proyek, misalnya `Documents\Project\SIMRS\khanza-aplikasi` | Folder aplikasi berisi 22.437 file (1,46 GB), antara lain `khanza.jar`, `sik.sql`, folder `lib` (369 file), installer JDK 25 dan XAMPP 8.2.12 | Tidak ada | Cek zip utuh sebelum ekstrak (tidak ada file korup) |
| 4 | Jalankan `xampp-windows-x64-8.2.12-0-VS16-installer.exe`. Pilih komponen Apache, MySQL, PHP, phpMyAdmin | XAMPP terpasang di `C:\xampp` | Peringatan: "Because an activated User Account Control (UAC) on your system some functions of XAMPP are possibly restricted" | Klik OK. Pasang di `C:\xampp`, bukan `C:\Program Files`. UAC tidak perlu dimatikan |
| 5 | Buka XAMPP Control Panel, klik **Start** di baris MySQL. Cek dengan `C:\xampp\mysql\bin\mysql.exe -u root -e "SELECT VERSION();"` | Muncul `10.4.32-MariaDB` | Tidak ada | |
| 6 | Buat database kosong: `C:\xampp\mysql\bin\mysql.exe -u root -e "CREATE DATABASE sik"` | Database `sik` muncul di `SHOW DATABASES` | `sik.sql` tidak berisi perintah `CREATE DATABASE`, jadi impor langsung akan gagal kalau database belum dibuat | Buat database `sik` dulu. Pakai nama `sik` karena itu nama bawaan yang dipakai aplikasi |
| 7 | Impor database bawaan dari Command Prompt atau Git Bash: `mysql -u root --default-character-set=utf8mb4 sik < sik.sql` | Selesai sekitar 23 detik tanpa error, 1.229 tabel (sekitar 85 MB) | PowerShell tidak mendukung operator `<` untuk mengalirkan file | Jalankan dari Command Prompt atau Git Bash, atau impor lewat phpMyAdmin (`http://localhost/phpmyadmin`) |
| 8 | Salin folder `webapps` dari `KhanzaHMSWindows` ke `C:\xampp\htdocs\` | `C:\xampp\htdocs\webapps` berisi 3.031 file | Tidak ada | |
| 9 | Di XAMPP Control Panel klik **Start** di baris Apache | `http://localhost/webapps/` bisa dibuka | Nota dan kwitansi Khanza gagal menampilkan QR code: `Call to undefined function ImageCreate()` di `phpqrcode\qrimage.php`. Penyebabnya, ekstensi GD di PHP belum aktif | Di `C:\xampp\php\php.ini`, ubah `;extension=gd` menjadi `extension=gd`, lalu Stop dan Start Apache |
| 10 | Instal Java lewat PowerShell: `winget install --id Oracle.JDK.25 -e` (atau jalankan `jdk-25_windows-x64_bin.exe`), buka PowerShell baru, jalankan `java -version` | Muncul `java version "25.0.5.1"` | Tidak ada | PowerShell yang sudah terbuka sebelum instalasi belum mengenali `java`, jadi buka jendela baru |
| 11 | Klik dua kali `Aplikasi.bat` (isi aslinya `java -jar -Xss2m -Xms32m -Xmx1024m khanza.jar`), login dengan akun admin bawaan Khanza | Jendela "SIM RS SIMRS Khanza" tampil, lalu menu utama setelah login | Jendela langsung tertutup sendiri. Kalau dijalankan dari Command Prompt, log menampilkan "Koneksi Berhasil" lalu `Graphics Device initialization failed for : d3d, sw` dan `no suitable pipeline found`. Penyebabnya, JavaFX 25 mencari `prism_d3d.dll` dan `prism_sw.dll` di folder `bin\`, sedangkan paket Khanza menaruhnya di `lib\` | Ubah `Aplikasi.bat` menjadi dua baris: `cd /d "%~dp0"` lalu `java -Djava.library.path=lib -jar -Xss2m -Xms32m -Xmx1024m khanza.jar`. File `.bat` lain (antrean, anjungan, dan lainnya) kemungkinan perlu perubahan yang sama |
| 12 | Instal DBeaver Community (`winget install --id DBeaver.DBeaver.Community -e`). Buat koneksi baru jenis **MariaDB** ke `localhost:3306`, database `sik`, user bawaan XAMPP. Klik **Test Connection**, unduh driver saat ditawarkan, lalu **Finish** | Database `sik` tampil di Database Navigator, dan `SELECT COUNT(*) FROM pasien;` berhasil dijalankan | Pasien yang baru didaftarkan di Khanza tidak terlihat di tab Data maupun di query "urutkan No RM terbesar" | Tekan **F5** untuk refresh tab Data. Cari pasien dengan nama (`WHERE nm_pasien LIKE '%nama%'`), bukan dengan urutan No RM, karena data contoh Khanza memakai No RM besar seperti `112384` sedangkan pasien baru mendapat No RM kecil |

## Hasil

Halaman login:

![Halaman login SIMRS Khanza](img/00-login.png)

Menu utama setelah login sebagai admin:

![Menu utama SIMRS Khanza](img/00-menu-utama.png)

Alur pendaftaran sampai billing sudah dicoba dengan pasien uji, lihat [alur pasien uji](alur-pasien-uji.md).

## Pengecekan setelah impor

```sql
-- Jumlah tabel hasil impor, harus 1229
SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'sik';

-- Ukuran database dalam MB
SELECT ROUND(SUM(data_length + index_length) / 1e6, 1)
FROM information_schema.tables WHERE table_schema = 'sik';
```

Database bawaan sudah berisi data contoh, misalnya 20 baris di tabel `pasien`. Data ini bawaan Khanza, bukan data proyek.

## Catatan

- **Pengaturan koneksi `setting\database.xml` terenkripsi.** Nilai host, port, nama database, user dan password tidak bisa dibaca atau diubah langsung. Kalau koneksi gagal, enkripsi nilai baru dengan `KhanzaPengenkripsiTeks.jar` yang ada di folder yang sama.
- **Installer JDK dan XAMPP di folder Khanza adalah salinan dari Google Drive pembuat Khanza.** Versi resminya bisa diunduh dari oracle.com dan apachefriends.org.
- **Kredensial tidak ditulis di dokumen ini.** Akun admin bawaan dan password database disimpan di luar repo sesuai aturan proyek.
- **Struktur tabel bawaan Khanza tidak diubah.** Tabel atau view tambahan untuk laporan dibuat terpisah.
