"""Simulated implementation / case study.
Memeriksa kualitas dua file Excel "sistem lama". Hanya membaca, file asli tidak diubah.

Jalankan dari folder repo:  python scripts/02_profil_kualitas_data.py
Hasil angka tampil di layar. Daftar pasangan pasien ganda disimpan ke
data/legacy/kandidat_pasien_ganda.csv untuk diperiksa manusia sebelum digabung.
Tambahkan --cek untuk membandingkan hasil dengan kunci_masalah.json.
"""
import datetime as dt
import json
import re
import sys
from difflib import SequenceMatcher
from itertools import combinations
from pathlib import Path

import openpyxl
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
FOLDER = Path(__file__).resolve().parent.parent / "data" / "legacy"
BULAN = {b: i for i, b in enumerate(
    "januari februari maret april mei juni juli agustus september oktober november desember".split(), 1)}
POLI = {"umum": "Umum", "anak": "Anak", "penyakit dalam": "Penyakit Dalam", "pd": "Penyakit Dalam",
        "interna": "Penyakit Dalam", "gigi": "Gigi", "kebidanan dan kandungan": "Kebidanan dan Kandungan",
        "kebidanan": "Kebidanan dan Kandungan", "kandungan": "Kebidanan dan Kandungan",
        "obgyn": "Kebidanan dan Kandungan"}
PENJAMIN = {"bpjs": "BPJS", "jkn": "BPJS", "bpjs kesehatan": "BPJS", "umum": "Umum", "pribadi": "Umum"}
KELAMIN = {"l": "L", "lk": "L", "laki-laki": "L", "p": "P", "pr": "P", "perempuan": "P"}


def baca(nama):
    # openpyxl dipakai langsung supaya tipe asli sel (teks, angka, tanggal) tidak diubah pandas
    baris = list(openpyxl.load_workbook(FOLDER / nama).worksheets[0].iter_rows(values_only=True))
    return pd.DataFrame(baris[1:], columns=baris[0], dtype=object)


def format_tanggal(v):
    if isinstance(v, dt.datetime):
        return "tanggal Excel"
    if re.fullmatch(r"\d{4}-\d\d-\d\d", v):
        return "teks 2000-11-20"
    if re.fullmatch(r"\d\d/\d\d/\d{4}", v):
        return "teks 19/09/1965"
    if re.fullmatch(r"\d\d-\d\d-\d\d", v):
        return "teks 29-09-62"
    return "teks 24 Oktober 1993"


def arti_tanggal(v):
    """Semua tanggal yang mungkin. Lebih dari satu berarti ambigu."""
    if isinstance(v, dt.datetime):
        return {v.date()}
    if m := re.fullmatch(r"(\d{4})-(\d\d)-(\d\d)", v):
        calon = [(m[1], m[2], m[3])]
    elif m := re.fullmatch(r"(\d\d)/(\d\d)/(\d{4})", v):
        calon = [(m[3], m[2], m[1]), (m[3], m[1], m[2])]  # hari/bulan atau bulan/hari
    elif m := re.fullmatch(r"(\d\d)-(\d\d)-(\d\d)", v):
        calon = [(a + m[3], m[2], m[1]) for a in ("19", "20")]  # abad tidak tertulis
    else:
        h, b, t = v.split()
        calon = [(t, BULAN[b.lower()], h)]
    hasil = set()
    for t, b, h in calon:
        try:
            d = dt.date(int(t), int(b), int(h))
        except ValueError:
            continue
        if d <= HARI_INI:
            hasil.add(d)
    return hasil


def rapikan_nama(v):
    return " ".join(v.split()).title()


def rapikan_hp(v):
    if v is None:
        return None
    d = re.sub(r"\D", "", v)
    return "0" + d[2:] if d.startswith("62") else d


def isi_nik(v):
    """Hari, bulan, dua angka tahun, dan jenis kelamin yang tersimpan di NIK."""
    if v is None:
        return None
    n = str(v)
    hari = int(n[6:8])
    return (hari - 40 if hari > 40 else hari), int(n[8:10]), n[10:12], ("P" if hari > 40 else "L")


def cocok_nik(d, nik):
    return (d.day, d.month, f"{d.year % 100:02d}") == nik[:3]


def mirip(a, b):
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()


def persen(n, total):
    return f"{n:>5} ({n / total:.1%})"


def kolom_kosong_dan_unik(df):
    for k in df:
        print(f"  {k:<18} kosong {persen(df[k].isna().sum(), len(df))}   nilai unik {df[k].nunique()}")


HARI_INI = dt.date(2026, 12, 15)  # tanggal data dibuat
R, K = baca("register_pasien_lama.xlsx"), baca("kunjungan_rawat_jalan_lama.xlsx")

# ---------------------------------------------------------------- register
print(f"\n=== REGISTER PASIEN, {len(R)} baris ===")
kolom_kosong_dan_unik(R)
R["nik"] = R["NIK"].map(isi_nik)
R["lahir"] = R["Tanggal Lahir"].map(arti_tanggal)
R["jk"] = R["Jenis Kelamin"].str.lower().map(KELAMIN)
R["penjamin"] = R["Penjamin"].str.lower().map(PENJAMIN)
R["hp"] = R["No HP"].map(rapikan_hp)
assert R["jk"].notna().all() and R["penjamin"].notna().all(), "ada penulisan baru yang belum dikenal"
assert (R["lahir"].map(len) > 0).all(), "ada tanggal lahir yang tidak terbaca"

print("\nFormat tanggal lahir:", R["Tanggal Lahir"].map(format_tanggal).value_counts().to_dict())
garis = R[R["Tanggal Lahir"].map(lambda v: isinstance(v, str) and "/" in v)]
bulan_hari = garis["Tanggal Lahir"].map(lambda v: int(v[3:5]) > 12)
print("Pasti bulan/hari (angka tengah > 12):", bulan_hari.sum())
lewat_nik = garis.apply(lambda r: r["nik"] is not None and r["nik"][:2] == (int(r["Tanggal Lahir"][3:5]), int(r["Tanggal Lahir"][:2]))
                        and r["nik"][0] != r["nik"][1], axis=1)
print("Terbukti bulan/hari (angka tengah > 12 atau lewat NIK):", (bulan_hari | lewat_nik).sum())
ambigu = R[R["lahir"].map(len) > 1]
ada_nik = ambigu[ambigu["nik"].notna()]
selesai = ada_nik.apply(lambda r: sum(cocok_nik(d, r["nik"]) for d in r["lahir"]) == 1, axis=1)
print(f"Tanggal lahir ambigu: {persen(len(ambigu), len(R))}, bisa dipastikan lewat NIK: {selesai.sum()}, belum: {len(ambigu) - selesai.sum()}")
bernik = R[R["nik"].notna()]
print("Tanggal lahir bertentangan dengan NIK:", (~bernik.apply(lambda r: any(cocok_nik(d, r["nik"]) for d in r["lahir"]), axis=1)).sum())
print("Jenis kelamin bertentangan dengan NIK:", (bernik["jk"] != bernik["nik"].str[3]).sum())
print("NIK tersimpan sebagai angka:", R["NIK"].map(lambda v: isinstance(v, int)).sum())
print("NIK bukan 16 digit:", (R["NIK"].dropna().astype(str).str.len() != 16).sum())
print("Cara menulis jenis kelamin:", R["Jenis Kelamin"].value_counts().to_dict())
print("Jenis kelamin bukan L/P:", persen((~R["Jenis Kelamin"].isin(["L", "P"])).sum(), len(R)))
print("Cara menulis penjamin:", R["Penjamin"].value_counts().to_dict())
print("Penjamin bukan BPJS/Umum:", persen((~R["Penjamin"].isin(["BPJS", "Umum"])).sum(), len(R)))
bpjs = R[R["penjamin"] == "BPJS"]
print(f"Pasien BPJS tanpa nomor kartu: {bpjs['No Kartu BPJS'].isna().sum()} dari {len(bpjs)}")
print("Pasien umum yang punya nomor kartu:", R.loc[R["penjamin"] == "Umum", "No Kartu BPJS"].notna().sum())
print("No HP bukan format 08xxxxxxxxxx:", (~R["No HP"].dropna().str.fullmatch(r"08\d+")).sum(), "dari", R["No HP"].notna().sum())

# ---------------------------------------------------------------- pasien ganda
pasangan = []
for i, j in combinations(R.index, 2):
    a, b = R.loc[i], R.loc[j]
    nik_sama = a["NIK"] is not None and b["NIK"] is not None and str(a["NIK"]) == str(b["NIK"])
    nama = mirip(a["Nama Pasien"], b["Nama Pasien"])
    if not nik_sama and nama < 0.75:
        continue
    lahir_cocok = bool(a["lahir"] & b["lahir"])
    bukti = {"NIK": nik_sama, "tanggal lahir": lahir_cocok, "alamat": mirip(a["Alamat"], b["Alamat"]) > 0.9,
             "No HP": a["hp"] is not None and a["hp"] == b["hp"],
             "kartu BPJS": a["No Kartu BPJS"] is not None and a["No Kartu BPJS"] == b["No Kartu BPJS"]}
    # nama mirip saja tidak cukup, harus ada minimal dua bukti lain (atau NIK sama)
    if nik_sama or sum(bukti.values()) >= 2:
        pasangan.append({"No RM 1": a["No RM"], "Nama 1": a["Nama Pasien"], "No RM 2": b["No RM"], "Nama 2": b["Nama Pasien"],
                         "Kemiripan nama": round(nama, 2), "Bukti sama": ", ".join(k for k, v in bukti.items() if v)})
G = pd.DataFrame(pasangan)
G.to_csv(FOLDER / "kandidat_pasien_ganda.csv", index=False, encoding="utf-8-sig")
nik_dobel = G["Bukti sama"].str.contains("NIK").sum()
print(f"\nKandidat pasien ganda: {len(G)} pasangan, {nik_dobel} lewat NIK sama, {len(G) - nik_dobel} hanya lewat bukti lain")
print("Nama ditulis beda di pasangan itu:", (G["Nama 1"] != G["Nama 2"]).sum())
ganda = set(G["No RM 1"]) | set(G["No RM 2"])
sama = R[R["Nama Pasien"].duplicated(keep=False)]
bukan = [r for r in sama["No RM"] if r not in ganda]
print(f"Baris dengan nama persis sama: {len(sama)}, yang bukan pasien ganda: {len(bukan)}")

# ---------------------------------------------------------------- kunjungan
print(f"\n=== KUNJUNGAN RAWAT JALAN, {len(K)} baris ===")
kolom_kosong_dan_unik(K)
K["poli"] = K["Poli"].map(lambda v: POLI[re.sub(r"^(poliklinik|poli)\s+", "", v.strip().lower())])
K["penjamin"] = K["Penjamin"].str.lower().map(PENJAMIN)
K["tgl"] = K["Tanggal Kunjungan"].map(arti_tanggal)
K["nama"] = K["Nama Pasien"].map(rapikan_nama)
print("\nFormat tanggal:", K["Tanggal Kunjungan"].map(format_tanggal).value_counts().to_dict())
teks = K["Tanggal Kunjungan"].map(lambda v: isinstance(v, str))
print("Tanggal sebagai teks:", persen(teks.sum(), len(K)))
g = K["Tanggal Kunjungan"].map(lambda v: isinstance(v, str) and "/" in v)
print("Angka tengah > 12 pada format garis miring:", K.loc[g, "Tanggal Kunjungan"].map(lambda v: int(v[3:5]) > 12).sum())
print("Cara menulis poli:", K["Poli"].nunique(), "untuk", K["poli"].nunique(), "poli:", K.groupby("poli")["Poli"].nunique().to_dict())
baku = {"Umum": "Poli Umum", "Anak": "Poli Anak", "Gigi": "Poli Gigi", "Penyakit Dalam": "Poli Penyakit Dalam",
        "Kebidanan dan Kandungan": "Poli Kebidanan dan Kandungan"}
print("Nama poli tidak baku:", persen((K["Poli"] != K["poli"].map(baku)).sum(), len(K)))
print("Penjamin bukan BPJS/Umum:", persen((~K["Penjamin"].isin(["BPJS", "Umum"])).sum(), len(K)))
print("No RM kosong:", persen(K["No RM"].isna().sum(), len(K)))
print("No RM yang tidak ada di register:", (~K["No RM"].dropna().isin(R["No RM"])).sum())

asli = ["Tanggal Kunjungan", "No RM", "Nama Pasien", "Poli", "Dokter", "Penjamin", "Keterangan"]
kembar = K[asli].astype(str).duplicated()
print("Baris tersimpan dua kali (persis sama):", persen(kembar.sum(), len(K)))
# garis miring di file ini selalu hari/bulan, jadi hari/bulan dipakai untuk tanggal yang ambigu
def tgl_kunjungan(v):
    calon = [d for d in arti_tanggal(v) if d.year >= 2024]
    if isinstance(v, str) and "/" in v:
        calon = [d for d in calon if d.day == int(v[:2]) and d.month == int(v[3:5])]
    return calon[0] if len(calon) == 1 else None
K["tanggal"] = K["Tanggal Kunjungan"].map(tgl_kunjungan)
print("Tanggal kunjungan yang tidak bisa dipastikan:", K["tanggal"].isna().sum(), "| rentang:", min(K["tanggal"].dropna()), "sampai", max(K["tanggal"].dropna()))
U = K[~kembar]
print("Kemungkinan dobel lain (RM, tanggal, poli, dokter, keterangan sama):",
      U[U["No RM"].notna()].duplicated(["No RM", "tanggal", "poli", "Dokter", "Keterangan"]).sum())

nama_reg = R.set_index("No RM")["Nama Pasien"]
B = K[K["No RM"].notna()].copy()
B["reg"] = B["No RM"].map(nama_reg)
beda = B["Nama Pasien"] != B["reg"]
print("Nama berbeda dari register:", persen(beda.sum(), len(B)), "dari baris ber-No RM")
print("  selesai dengan merapikan spasi dan huruf besar:", (beda & (B["nama"] == B["reg"])).sum())
sisa = B[beda & (B["nama"] != B["reg"])].copy()
sisa["skor"] = [mirip(a, b) for a, b in zip(sisa["nama"], sisa["reg"])]
print(f"  salah ketik/ejaan: {len(sisa)}, kemiripan terendah {sisa['skor'].min():.2f}")
print("  contoh:", sisa[["Nama Pasien", "reg"]].drop_duplicates().head(5).values.tolist())
kosong = K[K["No RM"].isna()]
peta = R.groupby("Nama Pasien")["No RM"].nunique()
print("No RM kosong, nama cocok ke tepat satu pasien:", kosong["nama"].map(peta).eq(1).sum(), "| ke lebih dari satu:", kosong["nama"].map(peta).gt(1).sum(), "| tidak cocok persis:", kosong["nama"].map(peta).isna().sum())
print("Kunjungan yang memakai No RM pasien ganda:", K["No RM"].isin(ganda).sum())

daftar = R.set_index("No RM")["Tanggal Daftar"]
print("Kunjungan sebelum tanggal daftar pasien:", sum(t is not None and t < daftar[r].date() for t, r in zip(B["tanggal"], B["No RM"])))
print("Penjamin kunjungan beda dari register:", (B["penjamin"] != B["No RM"].map(R.set_index("No RM")["penjamin"])).sum())
print("Laki-laki di poli kebidanan:", ((B["poli"] == "Kebidanan dan Kandungan") & (B["No RM"].map(R.set_index("No RM")["jk"]) == "L")).sum())
print("Dokter yang tercatat di lebih dari satu poli:", K.groupby("Dokter")["poli"].nunique().gt(1).sum())

if "--cek" in sys.argv:
    kunci = json.loads((FOLDER / "kunci_masalah.json").read_text(encoding="utf-8"))
    benar = {frozenset((d["no_rm_asli"], d["no_rm_ganda"])) for d in kunci["daftar_pasien_ganda"]}
    temuan = {frozenset(p) for p in zip(G["No RM 1"], G["No RM 2"])}
    print(f"\n=== CEK KUNCI ===\nPasien ganda ditemukan {len(benar & temuan)} dari {len(benar)}, salah tunjuk {len(temuan - benar)}")
    assert temuan == benar
    # Bulan/hari hanya terbukti kalau angka tengah > 12 atau ada NIK. Sisanya harus tetap tercatat ambigu.
    terbukti, disisipkan = (bulan_hari | lewat_nik).sum(), kunci["register"]["tgl_lahir_format_bulan_hari"]
    print(f"Format bulan/hari terbukti {terbukti} dari {disisipkan} yang disisipkan")
    assert terbukti <= disisipkan and disisipkan - terbukti <= len(ambigu) - selesai.sum()
