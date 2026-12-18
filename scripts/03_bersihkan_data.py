"""Simulated implementation / case study.
Membersihkan dua file Excel "sistem lama" dengan aturan yang tidak butuh keputusan rumah sakit.
File asli tidak diubah dan tidak ada baris yang dibuang.

Jalankan dari folder repo, setelah 02_profil_kualitas_data.py (skrip itu membuat kandidat_pasien_ganda.csv):
    python scripts/03_bersihkan_data.py

Hasil:
    data/clean/register_pasien_bersih.csv     (tidak di-commit)
    data/clean/kunjungan_bersih.csv           (tidak di-commit)
    docs/cleansing-log.md                     (ditulis ulang, angkanya dihitung dari data)

Yang sengaja TIDAK diubah, hanya diberi tanda di kolom Catatan: pasien ganda, NIK kosong, tanggal lahir yang tetap
ambigu, kunjungan tanpa No RM, dan baris kunjungan kembar.
"""
import csv
import datetime as dt
import re
import sys
from pathlib import Path

import openpyxl

sys.stdout.reconfigure(encoding="utf-8")
REPO = Path(__file__).resolve().parent.parent
LEGACY, CLEAN = REPO / "data" / "legacy", REPO / "data" / "clean"
HARI_INI = dt.date(2026, 12, 15)  # tanggal data dibuat, tidak ada tanggal lahir atau kunjungan sesudahnya
TANGGAL_ATURAN = "17 Desember 2026"
BULAN = {b: i for i, b in enumerate(
    "januari februari maret april mei juni juli agustus september oktober november desember".split(), 1)}
KELAMIN = {"l": "L", "lk": "L", "laki-laki": "L", "p": "P", "pr": "P", "perempuan": "P"}
PENJAMIN = {"bpjs": "BPJS", "jkn": "BPJS", "bpjs kesehatan": "BPJS", "umum": "Umum", "pribadi": "Umum"}
KODE_PJ = {"BPJS": "BPJ", "Umum": "A09"}  # kode di tabel penjab Khanza
POLI = {"umum": "Poli Umum", "anak": "Poli Anak", "penyakit dalam": "Poli Penyakit Dalam", "pd": "Poli Penyakit Dalam",
        "interna": "Poli Penyakit Dalam", "gigi": "Poli Gigi", "kebidanan dan kandungan": "Poli Kebidanan dan Kandungan",
        "kebidanan": "Poli Kebidanan dan Kandungan", "kandungan": "Poli Kebidanan dan Kandungan",
        "obgyn": "Poli Kebidanan dan Kandungan"}


def baca(nama):
    baris = list(openpyxl.load_workbook(LEGACY / nama).worksheets[0].iter_rows(values_only=True))
    return [dict(zip(baris[0], r)) for r in baris[1:]]


def kandidat_tanggal(v):
    """Semua tanggal yang mungkin untuk satu isi sel, tidak melewati HARI_INI. Lebih dari satu berarti ambigu."""
    if isinstance(v, dt.datetime):
        return {v.date()}
    if m := re.fullmatch(r"(\d{4})-(\d\d)-(\d\d)", v):
        susunan = [(m[1], m[2], m[3])]
    elif m := re.fullmatch(r"(\d\d)/(\d\d)/(\d{4})", v):
        susunan = [(m[3], m[2], m[1]), (m[3], m[1], m[2])]  # hari/bulan atau bulan/hari
    elif m := re.fullmatch(r"(\d\d)-(\d\d)-(\d\d)", v):
        susunan = [(a + m[3], m[2], m[1]) for a in ("19", "20")]  # abad tidak tertulis
    else:
        h, b, t = v.split()
        susunan = [(t, BULAN[b.lower()], h)]
    hasil = set()
    for t, b, h in susunan:
        try:
            d = dt.date(int(t), int(b), int(h))
        except ValueError:
            continue
        if d <= HARI_INI:
            hasil.add(d)
    return hasil


def tanggal_dari_nik(nik):
    """(hari, bulan, dua digit tahun) dari digit 7-12 NIK. Hari perempuan ditambah 40."""
    hari = int(nik[6:8])
    return (hari - 40 if hari > 40 else hari), int(nik[8:10]), nik[10:12]


def pilih_tanggal_lahir(v, nik):
    """Mengembalikan (tanggal atau None, ambigu?)."""
    calon = kandidat_tanggal(v)
    assert calon, f"tanggal lahir tidak terbaca: {v!r}"
    if len(calon) == 1:
        return next(iter(calon)), False
    if nik:
        h, b, y = tanggal_dari_nik(nik)
        cocok = [d for d in calon if (d.day, d.month, f"{d.year % 100:02d}") == (h, b, y)]
        if len(cocok) == 1:
            return cocok[0], False
    return None, True


def tanggal_kunjungan(v):
    calon = {d for d in kandidat_tanggal(v) if d.year >= 2024}
    if isinstance(v, str) and "/" in v:  # di file kunjungan garis miring selalu hari/bulan
        calon = {d for d in calon if (d.day, d.month) == (int(v[:2]), int(v[3:5]))}
    assert len(calon) == 1, f"tanggal kunjungan tidak pasti: {v!r}"
    return next(iter(calon))


def rapikan_hp(v):
    if v is None:
        return None
    d = re.sub(r"\D", "", v)
    return "0" + d[2:] if d.startswith("62") else d


def rapikan_nama(v):
    return " ".join(v.split()).title()


def tulis_csv(path, kolom, baris):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=kolom)
        w.writeheader()
        w.writerows(baris)


R, K = baca("register_pasien_lama.xlsx"), baca("kunjungan_rawat_jalan_lama.xlsx")
ganda_file = LEGACY / "kandidat_pasien_ganda.csv"
assert ganda_file.exists(), "jalankan scripts/02_profil_kualitas_data.py dulu"
GANDA = {}
for p in csv.DictReader(open(ganda_file, encoding="utf-8-sig")):
    GANDA[p["No RM 1"]], GANDA[p["No RM 2"]] = p["No RM 2"], p["No RM 1"]

# ------------------------------------------------------------------ register
hasil_r, h = [], {k: 0 for k in ("jk", "penjamin", "nik", "hp", "lahir_teks", "lahir_kosong", "daftar_teks")}
for r in R:
    nik = None if r["NIK"] is None else str(r["NIK"])
    jk = KELAMIN[r["Jenis Kelamin"].lower()]
    pj = PENJAMIN[r["Penjamin"].lower()]
    hp = rapikan_hp(r["No HP"])
    lahir, ambigu = pilih_tanggal_lahir(r["Tanggal Lahir"], nik)
    h["jk"] += jk != r["Jenis Kelamin"]
    h["penjamin"] += pj != r["Penjamin"]
    h["nik"] += isinstance(r["NIK"], int)
    h["hp"] += hp != r["No HP"]
    h["lahir_teks"] += isinstance(r["Tanggal Lahir"], str)
    h["lahir_kosong"] += ambigu
    catatan = []
    if nik is None:
        catatan.append("nik_kosong")
    if ambigu:
        catatan.append("tgl_lahir_ambigu")
    if r["No RM"] in GANDA:
        catatan.append("pasien_ganda_dengan_" + GANDA[r["No RM"]])
    hasil_r.append({"No RM": r["No RM"], "Nama Pasien": r["Nama Pasien"], "NIK": nik or "", "Jenis Kelamin": jk,
                    "Tanggal Lahir": lahir.isoformat() if lahir else "", "Alamat": r["Alamat"], "No HP": hp or "",
                    "Kode Penjamin": KODE_PJ[pj], "Penjamin": pj, "No Kartu BPJS": r["No Kartu BPJS"] or "",
                    "Tanggal Daftar": r["Tanggal Daftar"].date().isoformat(), "Catatan": ";".join(catatan)})
KOLOM_R = list(hasil_r[0])
tulis_csv(CLEAN / "register_pasien_bersih.csv", KOLOM_R, hasil_r)

# ------------------------------------------------------------------ kunjungan
nama_reg = {r["No RM"]: r["Nama Pasien"] for r in R}
rm_per_nama = {}
for r in R:
    rm_per_nama.setdefault(r["Nama Pasien"].casefold(), set()).add(r["No RM"])
terlihat, hasil_k = set(), []
k = {x: 0 for x in ("tanggal", "poli", "penjamin", "nama_reg", "nama_format", "nama_ketik", "nama_tanpa_rm", "dobel", "usulan")}
for r in K:
    poli = POLI[re.sub(r"^(poliklinik|poli)\s+", "", r["Poli"].strip().lower())]
    pj = PENJAMIN[r["Penjamin"].lower()]
    tgl = tanggal_kunjungan(r["Tanggal Kunjungan"])
    k["tanggal"] += isinstance(r["Tanggal Kunjungan"], str)
    k["poli"] += poli != r["Poli"]
    k["penjamin"] += pj != r["Penjamin"]
    rm, catatan, usulan = r["No RM"], [], ""
    if rm:
        nama = nama_reg[rm]
        if nama != r["Nama Pasien"]:
            k["nama_reg"] += 1
            if rapikan_nama(r["Nama Pasien"]) == nama:
                k["nama_format"] += 1
            else:
                k["nama_ketik"] += 1
        if rm in GANDA:
            catatan.append("rm_pasien_ganda")
    else:
        nama = rapikan_nama(r["Nama Pasien"])
        k["nama_tanpa_rm"] += nama != r["Nama Pasien"]
        catatan.append("no_rm_kosong")
        calon = rm_per_nama.get(nama.casefold(), set())
        if len(calon) == 1:
            usulan = next(iter(calon))
            k["usulan"] += 1
        elif calon:
            catatan.append("nama_cocok_beberapa_pasien")
    kunci = tuple(str(r[c]) for c in K[0])
    if kunci in terlihat:
        catatan.append("baris_kembar")
        k["dobel"] += 1
    terlihat.add(kunci)
    hasil_k.append({"Tanggal Kunjungan": tgl.isoformat(), "No RM": rm or "", "No RM Usulan": usulan, "Nama Pasien": nama,
                    "Poli": poli, "Dokter": r["Dokter"], "Kode Penjamin": KODE_PJ[pj], "Penjamin": pj,
                    "Keterangan": r["Keterangan"], "Catatan": ";".join(catatan)})
KOLOM_K = list(hasil_k[0])
tulis_csv(CLEAN / "kunjungan_bersih.csv", KOLOM_K, hasil_k)

# ------------------------------------------------------------------ pemeriksaan hasil (gagal keras kalau ada yang salah)
assert len(hasil_r) == len(R) and len(hasil_k) == len(K), "jumlah baris berubah"
assert len({x["No RM"] for x in hasil_r}) == len(R)
for x in hasil_r:
    assert x["Jenis Kelamin"] in ("L", "P") and x["Penjamin"] in KODE_PJ and len(x["Nama Pasien"]) <= 40
    assert len(x["Alamat"]) <= 200 and len(x["No Kartu BPJS"]) <= 25
    assert x["No HP"] == "" or re.fullmatch(r"08\d{8,11}", x["No HP"]), x["No HP"]
    assert x["NIK"] == "" or re.fullmatch(r"\d{16}", x["NIK"])
    if x["Tanggal Lahir"]:
        d = dt.date.fromisoformat(x["Tanggal Lahir"])
        assert d <= HARI_INI
        if x["NIK"]:  # tanggal dan jenis kelamin hasil pembersihan harus sama dengan yang tersimpan di NIK
            hh, bb, yy = tanggal_dari_nik(x["NIK"])
            assert (d.day, d.month, f"{d.year % 100:02d}") == (hh, bb, yy), x
            assert x["Jenis Kelamin"] == ("P" if int(x["NIK"][6:8]) > 40 else "L"), x
    else:
        assert "tgl_lahir_ambigu" in x["Catatan"]
assert sum(1 for x in hasil_r if not x["Tanggal Lahir"]) == h["lahir_kosong"]
assert sum(1 for x in hasil_r if "nik_kosong" in x["Catatan"]) == sum(r["NIK"] is None for r in R)
rm_ada = {x["No RM"] for x in hasil_r}
for x in hasil_k:
    assert dt.date(2024, 12, 15) <= dt.date.fromisoformat(x["Tanggal Kunjungan"]) <= HARI_INI
    assert x["Poli"] in set(POLI.values()) and x["Penjamin"] in KODE_PJ
    assert x["No RM"] == "" or x["No RM"] in rm_ada
    if x["No RM"]:
        assert x["Nama Pasien"] == nama_reg[x["No RM"]]
assert len({x["Poli"] for x in hasil_k}) == 5
reg_pj = {x["No RM"]: x["Penjamin"] for x in hasil_r}
assert all(x["Penjamin"] == reg_pj[x["No RM"]] for x in hasil_k if x["No RM"]), "penjamin kunjungan beda dari register"

# ------------------------------------------------------------------ ringkasan dan cleansing log
n_ambigu_awal = sum(len(kandidat_tanggal(r["Tanggal Lahir"])) > 1 for r in R)
n_ganda = len({x for x in GANDA})
n_nik_kosong = sum(r["NIK"] is None for r in R)
n_rm_kosong = sum(not r["No RM"] for r in K)
tanpa_usulan = n_rm_kosong - k["usulan"]
aturan = [
    ("CL-01", "Register, Jenis Kelamin", "Disamakan menjadi L atau P (`LK`, `l`, `Laki-laki` menjadi L; `PR`, `p`, `Perempuan` menjadi P)", h["jk"]),
    ("CL-02", "Register, Penjamin", "Disamakan menjadi BPJS atau Umum (`JKN`, `bpjs`, `BPJS Kesehatan` menjadi BPJS; `UMUM`, `umum`, `Pribadi` menjadi Umum). Kode Khanza ditambahkan: BPJ dan A09", h["penjamin"]),
    ("CL-03", "Register, NIK", "NIK yang tersimpan sebagai angka diubah menjadi teks 16 digit", h["nik"]),
    ("CL-04", "Register, No HP", "Hanya angka, awalan `62` diubah menjadi `0`. Semua hasil berformat `08` diikuti 8 sampai 11 digit", h["hp"]),
    ("CL-05", "Register, Tanggal Lahir", f"Teks diubah menjadi `YYYY-MM-DD`. Dari {n_ambigu_awal} tanggal yang bisa dibaca lebih dari satu cara, {n_ambigu_awal - h['lahir_kosong']} dipastikan lewat digit 7 sampai 12 NIK. Sisanya {h['lahir_kosong']} dikosongkan dan diberi tanda `tgl_lahir_ambigu`", h["lahir_teks"]),
    ("CL-06", "Kunjungan, Tanggal Kunjungan", "Teks diubah menjadi `YYYY-MM-DD`. Garis miring dibaca hari/bulan, karena tidak ada angka tengah di atas 12 pada kolom ini. Semua tanggal terbaca dan berada antara 15 Desember 2024 dan 15 Desember 2026", k["tanggal"]),
    ("CL-07", "Kunjungan, Poli", "19 penulisan disamakan menjadi 5 nama poli. Kode poli Khanza belum dipilih, lihat bagian di bawah", k["poli"]),
    ("CL-08", "Kunjungan, Penjamin", "Sama dengan CL-02", k["penjamin"]),
    ("CL-09", "Kunjungan, Nama Pasien (ada No RM)", f"Diganti dengan nama di register berdasarkan No RM. {k['nama_format']} baris hanya beda spasi atau huruf besar, {k['nama_ketik']} baris salah ketik", k["nama_reg"]),
    ("CL-10", "Kunjungan, Nama Pasien (tanpa No RM)", "Spasi ganda dihapus dan huruf besar dirapikan. Salah ketik tidak diperbaiki karena tidak ada acuan", k["nama_tanpa_rm"]),
]
tanda = [
    ("Pasien ganda", f"{n_ganda // 2} pasangan, {n_ganda} baris register", "`pasien_ganda_dengan_<No RM>`. Tidak digabung karena RS yang memutuskan No RM mana yang dipakai"),
    ("NIK kosong", f"{n_nik_kosong} baris", "`nik_kosong`. Tidak diisi karena NIK tidak boleh dikarang"),
    ("Tanggal lahir ambigu", f"{h['lahir_kosong']} baris", "`tgl_lahir_ambigu`, kolom tanggal dikosongkan"),
    ("Kunjungan tanpa No RM", f"{n_rm_kosong} baris", f"`no_rm_kosong`. Kolom `No RM Usulan` terisi untuk {k['usulan']} baris yang namanya cocok dengan tepat satu pasien, {tanpa_usulan} baris belum bisa diusulkan. Usulan belum dipakai sebagai No RM"),
    ("Baris kunjungan kembar", f"{k['dobel']} baris", "`baris_kembar` pada kemunculan kedua dan seterusnya. Tidak dihapus karena file tidak mencatat jam kunjungan, jadi bisa saja pasien memang datang dua kali"),
    ("Kunjungan memakai No RM pasien ganda", f"{sum('rm_pasien_ganda' in x['Catatan'] for x in hasil_k)} baris", "`rm_pasien_ganda`"),
]
lines = ["# Cleansing Log (Template 8)", "",
         "> **Simulated implementation / case study.** RS Sehat Nusantara (rumah sakit fiktif). Semua data sintetis.", "",
         "File ini ditulis ulang oleh [`scripts/03_bersihkan_data.py`](../scripts/03_bersihkan_data.py), jadi angkanya selalu sama dengan hasil skripnya.", "",
         f"**Tanggal aturan:** {TANGGAL_ATURAN} · **Sumber:** dua file di `data/legacy/` (tidak diubah) · **Hasil:** `data/clean/` (tidak di-commit, dibuat ulang oleh skrip)", "",
         f"Jumlah baris sebelum dan sesudah sama: register {len(R)}, kunjungan {len(K)}. Tidak ada baris yang dibuang atau digabung.", "",
         "## Aturan yang diterapkan", "", "| ID | Kolom | Aturan | Baris terdampak |", "|---|---|---|---:|"]
lines += [f"| {i} | {c} | {a} | {n} |" for i, c, a, n in aturan]
lines += ["", "## Hanya ditandai, belum diubah", "",
          "Bagian ini butuh keputusan rumah sakit, jadi di Catatan hanya diberi tanda.", "",
          "| Masalah | Jumlah | Tanda dan alasan |", "|---|---:|---|"]
lines += [f"| {a} | {b} | {c} |" for a, b, c in tanda]
lines += ["", "## Belum dikerjakan karena butuh keputusan di luar data", "",
          "- Pemilihan satu kode poli Khanza untuk tiap poli. Data bawaan Khanza punya dua kode untuk Penyakit Dalam, Anak, Kandungan, dan Umum.",
          f"- {len({r['Dokter'] for r in K})} dokter sistem lama belum ada di tabel `dokter` Khanza.",
          f"- Kolom Keterangan ({len({r['Keterangan'] for r in K})} uraian) belum berkode ICD-10, jadi belum bisa masuk ke `diagnosa_pasien`.",
          "- 21 dari 23 No RM yang sudah dipakai di Khanza juga dipakai di register lama untuk orang berbeda.",
          "- Kolom wajib `pasien` yang tidak ada di Excel (nama ibu, kelurahan, kecamatan, kabupaten, dan lainnya).", ""]
(REPO / "docs" / "cleansing-log.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
print("register", len(hasil_r), "kunjungan", len(hasil_k))
for i, c, a, n in aturan:
    print(i, c, n)
for a, b, c in tanda:
    print(a, b)
print("semua pemeriksaan lolos")
