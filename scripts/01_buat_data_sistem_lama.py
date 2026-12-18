"""Buat dua file Excel "sistem lama" RS Sehat Nusantara dari data Synthea.

Simulated implementation / case study. Semua data sintetis, tidak ada data pasien asli.

Data Synthea (latar Amerika Serikat) diubah ke konteks Indonesia: nama, NIK 16 digit,
alamat, dan penjamin BPJS/Umum. Lalu masalah kualitas data sengaja disisipkan untuk
meniru pencatatan semi-manual, dan setiap masalah dicatat di data/legacy/kunci_masalah.json.

Jalankan dari folder repo:  python scripts/01_buat_data_sistem_lama.py
"""
import json
import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

SEED = 42
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "synthea" / "csv"
OUT = ROOT / "data" / "legacy"
AKHIR = date(2026, 12, 15)  # tanggal data Synthea dibuat, dibuat tetap supaya hasil bisa diulang
AWAL = AKHIR - timedelta(days=730)  # sistem lama berisi 2 tahun terakhir
KELAS_RAJAL = {"ambulatory", "outpatient", "wellness"}  # cakupan proyek: rawat jalan

DEPAN_L = ["Muhammad", "Ahmad", "Budi", "Agus", "Andi", "Rizki", "Dedi", "Hendra", "Joko", "Eko",
           "Fajar", "Arif", "Bayu", "Dimas", "Yusuf", "Hadi", "Rudi", "Taufik", "Wahyu", "Irfan"]
DEPAN_P = ["Siti", "Nur", "Dewi", "Sri", "Ayu", "Rina", "Putri", "Fitri", "Indah", "Wulan",
           "Maya", "Ratna", "Yuni", "Dian", "Novi", "Anisa", "Rahma", "Intan", "Mega", "Kartika"]
BELAKANG_L = ["Saputra", "Wijaya", "Pratama", "Hidayat", "Santoso", "Kurniawan", "Setiawan",
              "Nugroho", "Permana", "Gunawan", "Firmansyah", "Ramadhan", "Maulana", "Purnomo", "Wibowo"]
BELAKANG_P = ["Rahmawati", "Susanti", "Lestari", "Utami", "Handayani", "Hasanah", "Puspitasari",
              "Wulandari", "Anggraini", "Safitri", "Kurniasih", "Maharani", "Novitasari", "Sulastri"]
MARGA = ["Siregar", "Nasution", "Harahap", "Lubis", "Simanjuntak", "Sitompul"]
JALAN = ["Jl. Pajajaran", "Jl. Merdeka", "Jl. Melati", "Jl. Kenanga", "Jl. Mawar", "Jl. Anggrek",
         "Jl. Cempaka", "Jl. Dahlia", "Jl. Flamboyan", "Jl. Raya Tajur", "Jl. Siliwangi"]
KECAMATAN = {"327101": "Bogor Selatan", "327102": "Bogor Timur", "327103": "Bogor Utara",
             "327104": "Bogor Tengah", "327105": "Bogor Barat", "327106": "Tanah Sareal"}
BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus",
         "September", "Oktober", "November", "Desember"]
VARIAN_NAMA = {"Muhammad": ["Muhamad", "M.", "Moh."], "Ahmad": ["Achmad", "Akhmad"], "Siti": ["St."],
               "Joko": ["Djoko"], "Yusuf": ["Jusuf", "Yusup"], "Dedi": ["Dedy"], "Rudi": ["Rudy"],
               "Nur": ["Noer"], "Putri": ["Putry"], "Fitri": ["Fitry"], "Wahyu": ["Wahju"], "Yuni": ["Juni"]}
# Nama poli baku -> (dokter fiktif, cara penulisan lain oleh petugas)
POLI = {
    "Poli Umum": (["dr. Rangga Aditya", "dr. Melati Kusumadewi"], ["POLI UMUM", "Umum", "Poli Umum "]),
    "Poli Anak": (["dr. Andini Prameswari, Sp.A", "dr. Bima Saktiawan, Sp.A"],
                  ["POLI ANAK", "Anak", "Poliklinik Anak"]),
    "Poli Penyakit Dalam": (["dr. Haris Gunadi, Sp.PD", "dr. Laras Widyaningrum, Sp.PD"],
                            ["Penyakit Dalam", "Interna", "Poli PD"]),
    "Poli Kebidanan dan Kandungan": (["dr. Ratih Puspitasari, Sp.OG"], ["Poli Kandungan", "OBGYN", "Kebidanan"]),
    "Poli Gigi": (["drg. Tegar Mahendra"], ["POLI GIGI", "Gigi"]),
}
PENJAMIN_VARIAN = {"BPJS": ["bpjs", "BPJS Kesehatan", "JKN"], "Umum": ["UMUM", "Pribadi", "umum"]}
JK_VARIAN = {"L": ["Laki-laki", "l", "LK"], "P": ["Perempuan", "p", "PR"]}

rng = random.Random(SEED)


def nama_acak(gender):
    depan, belakang = (DEPAN_L, BELAKANG_L) if gender == "M" else (DEPAN_P, BELAKANG_P)
    satu, dua = rng.sample(depan, 2)
    tengah = f" {dua}" if rng.random() < 0.7 else ""  # nama tengah supaya nama kembar jarang
    return f"{satu}{tengah} {rng.choice(MARGA if rng.random() < 0.1 else belakang)}"


def varian_nama(nama):
    """Ejaan lain dari nama yang sama, seperti yang ditulis petugas berbeda."""
    depan, _, belakang = nama.partition(" ")
    for _ in range(10):
        if depan in VARIAN_NAMA and rng.random() < 0.6:
            hasil = f"{rng.choice(VARIAN_NAMA[depan])} {belakang}"
        elif "u" in belakang and rng.random() < 0.5:  # ejaan lama: u ditulis oe
            hasil = f"{depan} {belakang.replace('u', 'oe', 1)}"
        else:  # salah ketik: dua huruf bertukar
            i = rng.randrange(1, len(belakang) - 1)
            hasil = f"{depan} {belakang[:i]}{belakang[i + 1]}{belakang[i]}{belakang[i + 2:]}"
        if hasil != nama:
            return hasil
    return nama.upper()


def ketik_ulang(nama):
    """Nama yang sama tetapi beda huruf besar/kecil atau spasi."""
    return rng.choice([nama.upper(), nama.lower(), nama + " ", nama.replace(" ", "  ", 1)])


def tulis_tanggal(d, gaya):
    return {"date": d, "dmy": d.strftime("%d/%m/%Y"), "iso": d.isoformat(), "dmy2": d.strftime("%d-%m-%y"),
            "panjang": f"{d.day} {BULAN[d.month - 1]} {d.year}", "mdy": d.strftime("%m/%d/%Y")}[gaya]


def buat_nik(kode, lahir, gender, terpakai):
    """NIK 16 digit: kode wilayah, tanggal lahir (perempuan +40), nomor urut."""
    dasar = f"{kode}{lahir.day + (40 if gender == 'F' else 0):02d}{lahir.month:02d}{lahir.year % 100:02d}"
    urut = rng.randint(1, 50)
    while f"{dasar}{urut:04d}" in terpakai:
        urut += 1
    terpakai.add(f"{dasar}{urut:04d}")
    return f"{dasar}{urut:04d}"


def tulis_hp(nomor):
    gaya = rng.choices(["polos", "strip", "spasi", "+62", "62", "kosong"], weights=[50, 15, 10, 10, 5, 10])[0]
    return {"polos": nomor, "strip": f"{nomor[:4]}-{nomor[4:8]}-{nomor[8:]}",
            "spasi": f"{nomor[:4]} {nomor[4:8]} {nomor[8:]}", "+62": "+62" + nomor[1:],
            "62": "62" + nomor[1:], "kosong": ""}[gaya]


def pilih_poli(teks, umur):
    teks = teks.lower()
    if "prenatal" in teks or "pregnan" in teks:
        return "Poli Kebidanan dan Kandungan"
    if "dental" in teks:
        return "Poli Gigi"
    if umur < 18:
        return "Poli Anak"
    if any(k in teks for k in ("hypertension", "diabetes", "chronic", "heart", "kidney", "renal", "hyperlipidemia")):
        return "Poli Penyakit Dalam"
    return "Poli Umum"


def main():
    terjemahan = pd.read_csv(Path(__file__).with_name("terjemahan_keterangan.csv")).set_index("inggris")["indonesia"]
    semua_pasien = pd.read_csv(SRC / "patients.csv", usecols=["Id", "BIRTHDATE", "DEATHDATE", "GENDER"])
    wafat = semua_pasien.set_index("Id")["DEATHDATE"].map(lambda t: pd.to_datetime(t).date() if isinstance(t, str) else None)

    kunj = pd.read_csv(SRC / "encounters.csv",
                       usecols=["START", "PATIENT", "ENCOUNTERCLASS", "DESCRIPTION", "REASONDESCRIPTION"])
    # START dari Synthea dalam UTC. RS ada di Bogor, jadi tanggal kunjungan dihitung dalam WIB.
    kunj["tgl"] = pd.to_datetime(kunj["START"], utc=True).dt.tz_convert("Asia/Jakarta").dt.date
    kunj = kunj[kunj["ENCOUNTERCLASS"].isin(KELAS_RAJAL) & (kunj["tgl"] >= AWAL) & (kunj["tgl"] <= AKHIR)]
    # Synthea mencatat penerbitan surat kematian sebagai kunjungan wellness. Itu bukan pasien berobat.
    kunj = kunj[kunj["DESCRIPTION"] != "Death Certification"]
    kunj = kunj[[w is None or t <= w for t, w in zip(kunj["tgl"], kunj["PATIENT"].map(wafat))]]
    kunj = kunj.sort_values(["tgl", "PATIENT"]).reset_index(drop=True)
    sumber = kunj["REASONDESCRIPTION"].fillna(kunj["DESCRIPTION"])
    belum = sorted(set(sumber) - set(terjemahan.index))
    assert not belum, f"Tambahkan terjemahan di terjemahan_keterangan.csv untuk: {belum}"

    pasien = semua_pasien[semua_pasien["Id"].isin(kunj["PATIENT"])].copy()
    pasien["lahir"] = pd.to_datetime(pasien["BIRTHDATE"]).dt.date
    pasien["pertama"] = pasien["Id"].map(kunj.groupby("PATIENT")["tgl"].min())
    pasien = pasien.sort_values(["pertama", "Id"]).reset_index(drop=True)  # No RM urut waktu daftar

    # 1. Data pasien yang benar (sebelum dirusak)
    nik_terpakai, benar = set(), {}
    for i, p in enumerate(pasien.itertuples(), start=1):
        kode = rng.choice(list(KECAMATAN))
        penjamin = "BPJS" if rng.random() < 0.7 else "Umum"  # brief: mayoritas pasien JKN
        benar[p.Id] = dict(
            no_rm=f"{i:06d}", nama=nama_acak(p.GENDER), nik=buat_nik(kode, p.lahir, p.GENDER, nik_terpakai),
            jk="L" if p.GENDER == "M" else "P", lahir=p.lahir, penjamin=penjamin,
            alamat=(f"{rng.choice(JALAN)} No. {rng.randint(1, 150)} RT {rng.randint(1, 12):02d}/"
                    f"RW {rng.randint(1, 15):02d}, Kec. {KECAMATAN[kode]}, Kota Bogor"),
            hp=f"08{rng.choice(['12', '13', '21', '22', '52', '57', '77', '81', '95'])}{rng.randint(10**6, 10**8 - 1)}",
            no_bpjs=f"000{rng.randint(10**9, 10**10 - 1)}" if penjamin == "BPJS" else "",
            tgl_daftar=max(p.lahir, p.pertama - timedelta(days=rng.randint(0, 1500))),  # tidak sebelum lahir
        )

    # 2. Pasien ganda: didaftarkan ulang dengan No RM baru dan ejaan nama berbeda
    tgl_per_pasien = kunj.groupby("PATIENT")["tgl"].apply(sorted)
    calon = [pid for pid in benar if len(tgl_per_pasien[pid]) >= 2]
    ganda = {}
    for j, pid in enumerate(rng.sample(calon, round(0.07 * len(benar)))):
        b = benar[pid]
        ganda[pid] = dict(b, no_rm=f"{len(benar) + j + 1:06d}", nama=varian_nama(b["nama"]),
                          nik=b["nik"] if rng.random() < 0.5 else "",
                          tgl_daftar=rng.choice(tgl_per_pasien[pid][1:]))

    # 3. Register pasien dengan masalah yang disengaja
    k = dict(nik_kosong=0, nik_tersimpan_angka=0, tgl_lahir_format_bulan_hari=0, jk_tidak_baku=0,
             penjamin_tidak_baku=0, bpjs_tanpa_no_kartu=0, hp_kosong=0)
    register = []
    for b in list(benar.values()) + list(ganda.values()):
        asli = b["no_rm"] <= f"{len(benar):06d}"
        nik = b["nik"]
        if asli and rng.random() < 0.12:
            nik, k["nik_kosong"] = "", k["nik_kosong"] + 1
        elif nik and rng.random() < 0.04:  # NIK diketik sebagai angka, Excel menampilkan 3,27E+15
            nik, k["nik_tersimpan_angka"] = int(nik), k["nik_tersimpan_angka"] + 1
        gaya = rng.choices(["dmy", "date", "iso", "dmy2", "panjang", "mdy"], weights=[40, 17, 20, 10, 10, 3])[0]
        k["tgl_lahir_format_bulan_hari"] += gaya == "mdy"
        jk = b["jk"]
        if rng.random() < 0.08:
            jk, k["jk_tidak_baku"] = rng.choice(JK_VARIAN[jk]), k["jk_tidak_baku"] + 1
        penjamin = b["penjamin"]
        if rng.random() < 0.2:
            penjamin, k["penjamin_tidak_baku"] = rng.choice(PENJAMIN_VARIAN[penjamin]), k["penjamin_tidak_baku"] + 1
        no_bpjs = b["no_bpjs"]
        if no_bpjs and rng.random() < 0.05:
            no_bpjs, k["bpjs_tanpa_no_kartu"] = "", k["bpjs_tanpa_no_kartu"] + 1
        hp = tulis_hp(b["hp"])
        k["hp_kosong"] += hp == ""
        register.append({"No RM": b["no_rm"], "Nama Pasien": b["nama"], "NIK": nik, "Jenis Kelamin": jk,
                         "Tanggal Lahir": tulis_tanggal(b["lahir"], gaya), "Alamat": b["alamat"], "No HP": hp,
                         "Penjamin": penjamin, "No Kartu BPJS": no_bpjs, "Tanggal Daftar": b["tgl_daftar"]})
    register = pd.DataFrame(register)

    # 4. Kunjungan rawat jalan, diketik ulang oleh perawat poli
    kk = dict(no_rm_kosong=0, nama_salah_eja=0, nama_beda_kapital_spasi=0, poli_tidak_baku=0,
              penjamin_tidak_baku=0, tanggal_sebagai_teks=0, baris_dobel=0, pakai_no_rm_ganda=0)
    kunjungan = []
    for v in kunj.itertuples():
        b = benar[v.PATIENT]
        g = ganda.get(v.PATIENT)
        if g and v.tgl >= g["tgl_daftar"] and (v.tgl == g["tgl_daftar"] or rng.random() < 0.6):
            b, kk["pakai_no_rm_ganda"] = g, kk["pakai_no_rm_ganda"] + 1
        rm = b["no_rm"]
        if rng.random() < 0.03:
            rm, kk["no_rm_kosong"] = "", kk["no_rm_kosong"] + 1
        nama, acak = b["nama"], rng.random()
        if acak < 0.05:
            nama, kk["nama_salah_eja"] = varian_nama(nama), kk["nama_salah_eja"] + 1
        elif acak < 0.15:
            nama, kk["nama_beda_kapital_spasi"] = ketik_ulang(nama), kk["nama_beda_kapital_spasi"] + 1
        keterangan = v.REASONDESCRIPTION if isinstance(v.REASONDESCRIPTION, str) else v.DESCRIPTION
        umur = (v.tgl - b["lahir"]).days // 365
        poli = pilih_poli(f"{v.DESCRIPTION} {keterangan}", umur)
        # Cek kewajaran sebelum data dirusak: kunjungan di antara lahir dan wafat, setelah tanggal daftar, poli sesuai pasien
        assert b["lahir"] <= v.tgl and (wafat[v.PATIENT] is None or v.tgl <= wafat[v.PATIENT]), (v.PATIENT, v.tgl)
        assert b["tgl_daftar"] <= v.tgl, (b["no_rm"], v.tgl)
        assert poli != "Poli Kebidanan dan Kandungan" or b["jk"] == "P", (b["no_rm"], keterangan)
        assert (poli == "Poli Anak") == (umur < 18) or poli in ("Poli Gigi", "Poli Kebidanan dan Kandungan"), (b["no_rm"], umur, poli)
        dokter = rng.choice(POLI[poli][0])
        if rng.random() < 0.15:
            poli, kk["poli_tidak_baku"] = rng.choice(POLI[poli][1]), kk["poli_tidak_baku"] + 1
        penjamin = b["penjamin"]
        if rng.random() < 0.15:
            penjamin, kk["penjamin_tidak_baku"] = rng.choice(PENJAMIN_VARIAN[penjamin]), kk["penjamin_tidak_baku"] + 1
        tgl = v.tgl
        if rng.random() < 0.2:
            tgl = tulis_tanggal(v.tgl, rng.choice(["dmy", "iso", "dmy2", "panjang"]))
            kk["tanggal_sebagai_teks"] += 1
        baris = {"Tanggal Kunjungan": tgl, "No RM": rm, "Nama Pasien": nama, "Poli": poli, "Dokter": dokter,
                 "Penjamin": penjamin, "Keterangan": terjemahan[keterangan]}
        kunjungan.append(baris)
        if rng.random() < 0.01:  # tersimpan dua kali
            kunjungan.append(dict(baris))
            kk["baris_dobel"] += 1
    kunjungan = pd.DataFrame(kunjungan)

    # 5. Simpan Excel dan kunci jawaban
    OUT.mkdir(parents=True, exist_ok=True)
    label = pd.DataFrame({"Keterangan": [
        "Simulated implementation / case study.",
        "RS Sehat Nusantara adalah rumah sakit fiktif. Semua data sintetis (Synthea), bukan data pasien asli.",
        "Masalah kualitas data sengaja dibuat untuk meniru pencatatan semi-manual.",
    ]})
    for nama_file, sheet, df in [("register_pasien_lama.xlsx", "Register Pasien", register),
                                 ("kunjungan_rawat_jalan_lama.xlsx", "Kunjungan", kunjungan)]:
        with pd.ExcelWriter(OUT / nama_file) as xl:
            df.to_excel(xl, sheet_name=sheet, index=False)
            label.to_excel(xl, sheet_name="Keterangan", index=False)

    semua_nama = pd.Series([b["nama"] for b in benar.values()])
    kunci = {
        "label": "Simulated implementation / case study",
        "seed": SEED, "periode_kunjungan": [AWAL.isoformat(), AKHIR.isoformat()],
        "register": {"baris": len(register), "pasien_unik": len(benar), **k,
                     "pasien_ganda": len(ganda),
                     "pasien_ganda_nik_kosong": sum(g["nik"] == "" for g in ganda.values()),
                     "nama_sama_tapi_orang_berbeda": int(semua_nama.duplicated(keep=False).sum())},
        "kunjungan": {"baris": len(kunjungan), **kk},
        "daftar_pasien_ganda": [{"no_rm_asli": benar[pid]["no_rm"], "nama_asli": benar[pid]["nama"],
                                 "no_rm_ganda": g["no_rm"], "nama_ganda": g["nama"],
                                 "didaftarkan_ulang": g["tgl_daftar"].isoformat()} for pid, g in ganda.items()],
        "synthea_id_ke_no_rm": {pid: b["no_rm"] for pid, b in benar.items()},
    }
    (OUT / "kunci_masalah.json").write_text(json.dumps(kunci, indent=2, ensure_ascii=False), encoding="utf-8")

    # 6. Cek mandiri
    rm_register = set(register["No RM"])
    assert len(rm_register) == len(register), "No RM di register harus unik"
    assert all(len(str(n)) == 16 and str(n).isdigit() for n in register["NIK"] if n != ""), "NIK harus 16 digit"
    assert (register["NIK"] == "").sum() == k["nik_kosong"] + kunci["register"]["pasien_ganda_nik_kosong"]
    assert set(kunjungan["No RM"]) - {""} <= rm_register, "Setiap No RM kunjungan harus ada di register"
    assert len(register) == len(benar) + len(ganda)
    assert all(b["lahir"] <= b["tgl_daftar"] for b in list(benar.values()) + list(ganda.values())), "Daftar sebelum lahir"
    print(json.dumps({"register": kunci["register"], "kunjungan": kunci["kunjungan"]}, indent=2))


if __name__ == "__main__":
    main()
