-- Simulated implementation / case study
-- Jejak pasien uji dari pendaftaran sampai pembayaran. Hanya membaca, tidak mengubah data.

-- 1. Baris pasien yang baru didaftarkan (form Pasien)
SELECT no_rkm_medis, nm_pasien, no_ktp, jk, tgl_lahir, alamat, kd_pj, tgl_daftar
FROM pasien
WHERE nm_pasien LIKE 'PASIEN UJI%';

-- 2. Kunjungan, tindakan, dan nota pasien yang sama
SELECT r.no_rawat, p.nm_pasien, po.nm_poli, r.stts, r.status_bayar,
       r.biaya_reg, t.biaya_rawat, n.no_nota, d.nama_bayar, d.besar_bayar
FROM reg_periksa r
JOIN pasien p            ON p.no_rkm_medis = r.no_rkm_medis
JOIN poliklinik po       ON po.kd_poli = r.kd_poli
JOIN rawat_jl_dr t       ON t.no_rawat = r.no_rawat
JOIN nota_jalan n        ON n.no_rawat = r.no_rawat
JOIN detail_nota_jalan d ON d.no_rawat = r.no_rawat
WHERE p.nm_pasien LIKE 'PASIEN UJI%';

-- 3. Tagihan dibandingkan dengan uang yang benar-benar diterima, per kunjungan.
--    Tiap tabel dijumlahkan dulu per no_rawat supaya join tidak menggandakan nilai.
SELECT r.no_rawat, r.no_rkm_medis, pj.png_jawab AS penjamin, r.status_bayar,
       COALESCE(b.total, 0)  AS tagihan,
       COALESCE(d.bayar, 0)  AS diterima,
       COALESCE(pp.sisa, 0)  AS sisa_piutang
FROM reg_periksa r
JOIN penjab pj ON pj.kd_pj = r.kd_pj
LEFT JOIN (SELECT no_rawat, SUM(totalbiaya)  AS total FROM billing           GROUP BY no_rawat) b  ON b.no_rawat  = r.no_rawat
LEFT JOIN (SELECT no_rawat, SUM(besar_bayar) AS bayar FROM detail_nota_jalan GROUP BY no_rawat) d  ON d.no_rawat  = r.no_rawat
LEFT JOIN (SELECT no_rawat, SUM(sisapiutang) AS sisa  FROM piutang_pasien    GROUP BY no_rawat) pp ON pp.no_rawat = r.no_rawat
WHERE r.tgl_registrasi = '2026-12-15'
ORDER BY r.no_rawat;
