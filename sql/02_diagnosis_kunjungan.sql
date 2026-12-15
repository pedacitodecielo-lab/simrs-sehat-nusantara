-- Simulated implementation / case study
-- Diagnosis pasien rawat jalan pada satu tanggal. Hanya membaca, tidak mengubah data.
-- Ganti @tanggal dengan tanggal yang ditanyakan, misalnya CURDATE() - INTERVAL 1 DAY untuk kemarin.
SET @tanggal = (SELECT MAX(r.tgl_registrasi) FROM reg_periksa r JOIN diagnosa_pasien d ON d.no_rawat = r.no_rawat
                WHERE r.status_lanjut = 'Ralan');

SELECT r.tgl_registrasi, r.no_rawat, r.no_rkm_medis, po.nm_poli, dk.nm_dokter,
       d.prioritas, d.kd_penyakit, py.nm_penyakit
FROM reg_periksa r
JOIN poliklinik po          ON po.kd_poli = r.kd_poli
JOIN dokter dk              ON dk.kd_dokter = r.kd_dokter
LEFT JOIN diagnosa_pasien d ON d.no_rawat = r.no_rawat AND d.status = 'Ralan'
LEFT JOIN penyakit py       ON py.kd_penyakit = d.kd_penyakit
WHERE r.tgl_registrasi = @tanggal AND r.status_lanjut = 'Ralan'
ORDER BY r.no_rawat, d.prioritas;   -- prioritas 1 = diagnosis utama

-- Kunjungan rawat jalan yang belum punya diagnosis
SELECT COUNT(*) AS kunjungan, SUM(d.no_rawat IS NULL) AS tanpa_diagnosis
FROM reg_periksa r
LEFT JOIN (SELECT DISTINCT no_rawat FROM diagnosa_pasien WHERE status = 'Ralan') d ON d.no_rawat = r.no_rawat
WHERE r.status_lanjut = 'Ralan';
