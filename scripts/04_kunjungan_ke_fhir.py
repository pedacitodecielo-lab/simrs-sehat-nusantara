"""Simulated implementation / case study.
Mengambil satu kunjungan rawat jalan dari database Khanza dan membuat JSON FHIR R4: Patient, Encounter, dan, kalau ada
datanya, Condition dan Observation. Hanya membaca database. Hanya untuk data sintetis.

    python scripts/04_kunjungan_ke_fhir.py --uji                       pengujian builder, tanpa database
    python scripts/04_kunjungan_ke_fhir.py 2026/12/15/000002           cetak JSON satu kunjungan
    python scripts/04_kunjungan_ke_fhir.py 2026/12/15/000002 --simpan  tulis ke docs/fhir/
    python scripts/04_kunjungan_ke_fhir.py 2026/12/15/000002 --validasi  kirim ke $validate di server HAPI (tidak menyimpan)
    tambahkan --contoh untuk Condition dan Observation dari baris uji (pasien uji belum punya diagnosis dan pemeriksaan)

Koneksi memakai env KHANZA_MYSQL (default C:/xampp/mysql/bin/mysql.exe), KHANZA_DB_USER (default root) dan
KHANZA_DB_PASSWORD (default kosong, bawaan XAMPP). Kredensial tidak boleh ditulis di file ini.
"""
import json
import os
import re
import subprocess
import sys
import urllib.request
import uuid
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
OUT = Path(__file__).resolve().parent.parent / "docs" / "fhir"
NS = uuid.UUID("5ebcd1a6-0e1b-4c25-9c58-3f6c5a0e7a10")  # ruang nama tetap supaya ID selalu sama untuk data yang sama
SYS_MRN = "https://sehat-nusantara.example/id/no-rkm-medis"
SYS_RAWAT = "https://sehat-nusantara.example/id/no-rawat"
SYS_NIK = "https://fhir.kemkes.go.id/id/nik"
TAG = {"system": "https://sehat-nusantara.example/tag", "code": "simulated-synthetic"}
HAPI = "https://hapi.fhir.org/baseR4"
STATUS_ENCOUNTER = {"Belum": "arrived", "Sudah": "finished", "Batal": "cancelled"}  # status lain belum dipetakan
GENDER = {"L": "male", "P": "female"}


def rid(*bagian):
    return str(uuid.uuid5(NS, "|".join(bagian)))


def patient(r):
    p = {"resourceType": "Patient", "id": rid("pasien", r["no_rkm_medis"]), "meta": {"tag": [TAG]},
         "identifier": [{"system": SYS_MRN, "value": r["no_rkm_medis"]}],
         "name": [{"use": "official", "text": r["nm_pasien"]}], "gender": GENDER[r["jk"]], "birthDate": r["tgl_lahir"]}
    if r.get("no_ktp"):
        p["identifier"].insert(0, {"system": SYS_NIK, "value": r["no_ktp"]})
    if r.get("alamat"):
        p["address"] = [{"use": "home", "text": r["alamat"]}]
    if r.get("no_tlp") and r["no_tlp"] not in ("-", "0"):
        p["telecom"] = [{"system": "phone", "value": r["no_tlp"]}]
    return p


def encounter(r):
    assert r["status_lanjut"] == "Ralan", "hanya rawat jalan yang dipetakan"
    if r["stts"] not in STATUS_ENCOUNTER:
        raise ValueError(f"stts {r['stts']!r} belum dipetakan")
    return {"resourceType": "Encounter", "id": rid("kunjungan", r["no_rawat"]), "meta": {"tag": [TAG]},
            "identifier": [{"system": SYS_RAWAT, "value": r["no_rawat"]}],
            "status": STATUS_ENCOUNTER[r["stts"]],
            "class": {"system": "http://terminology.hl7.org/CodeSystem/v3-ActCode", "code": "AMB", "display": "ambulatory"},
            "subject": {"reference": "Patient/" + rid("pasien", r["no_rkm_medis"]), "display": r["nm_pasien"]},
            "participant": [{"individual": {"display": r["nm_dokter"]}}],
            "period": {"start": f"{r['tgl_registrasi']}T{r['jam_reg']}+07:00"},  # WIB
            "location": [{"location": {"display": r["nm_poli"]}}],
            "serviceProvider": {"display": "RS Sehat Nusantara (fiktif)"}}


def condition(r, d):
    return {"resourceType": "Condition", "id": rid("diagnosis", r["no_rawat"], d["kd_penyakit"]), "meta": {"tag": [TAG]},
            "clinicalStatus": {"coding": [{"system": "http://terminology.hl7.org/CodeSystem/condition-clinical", "code": "active"}]},
            "verificationStatus": {"coding": [{"system": "http://terminology.hl7.org/CodeSystem/condition-ver-status", "code": "confirmed"}]},
            "category": [{"coding": [{"system": "http://terminology.hl7.org/CodeSystem/condition-category", "code": "encounter-diagnosis"}]}],
            "code": {"coding": [{"system": "http://hl7.org/fhir/sid/icd-10", "code": d["kd_penyakit"], "display": d["nm_penyakit"]}]},
            "subject": {"reference": "Patient/" + rid("pasien", r["no_rkm_medis"])},
            "encounter": {"reference": "Encounter/" + rid("kunjungan", r["no_rawat"])}}


def angka(teks):
    """Angka dari kolom teks Khanza, koma desimal diterima. None kalau kosong atau bukan angka."""
    t = (teks or "").strip().replace(",", ".")
    return float(t) if re.fullmatch(r"\d+(\.\d+)?", t) else None


def observasi(r, m):
    """Tanda vital dari satu baris pemeriksaan_ralan. Mengembalikan (daftar Observation, daftar kolom yang dilewati)."""
    waktu = f"{m['tgl_perawatan']}T{m['jam_rawat']}+07:00"

    def dasar(kode, nama, kunci):
        return {"resourceType": "Observation", "id": rid("observasi", r["no_rawat"], m["tgl_perawatan"], m["jam_rawat"], kunci),
                "meta": {"tag": [TAG]}, "status": "final",
                "category": [{"coding": [{"system": "http://terminology.hl7.org/CodeSystem/observation-category", "code": "vital-signs"}]}],
                "code": {"coding": [{"system": "http://loinc.org", "code": kode, "display": nama}]},
                "subject": {"reference": "Patient/" + rid("pasien", r["no_rkm_medis"])},
                "encounter": {"reference": "Encounter/" + rid("kunjungan", r["no_rawat"])}, "effectiveDateTime": waktu}

    def ukuran(kolom, kode, nama, satuan, kode_ucum):
        v = angka(m.get(kolom))
        if v is None:
            return None
        o = dasar(kode, nama, kolom)
        o["valueQuantity"] = {"value": v, "unit": satuan, "system": "http://unitsofmeasure.org", "code": kode_ucum}
        return o

    hasil, lewat = [], []
    for kolom, kode, nama, satuan, ucum in (("suhu_tubuh", "8310-5", "Body temperature", "Cel", "Cel"),
                                            ("nadi", "8867-4", "Heart rate", "/min", "/min"),
                                            ("respirasi", "9279-1", "Respiratory rate", "/min", "/min"),
                                            ("tinggi", "8302-2", "Body height", "cm", "cm"),
                                            ("berat", "29463-7", "Body weight", "kg", "kg"),
                                            ("spo2", "59408-5", "Oxygen saturation in Arterial blood by Pulse oximetry", "%", "%")):
        o = ukuran(kolom, kode, nama, satuan, ucum)
        (hasil.append(o) if o else lewat.append(kolom))
    tensi = re.fullmatch(r"\s*(\d{2,3})\s*/\s*(\d{2,3})\s*", m.get("tensi") or "")
    if tensi:
        o = dasar("85354-9", "Blood pressure panel with all children optional", "tensi")
        o["component"] = [{"code": {"coding": [{"system": "http://loinc.org", "code": c, "display": n}]},
                           "valueQuantity": {"value": float(v), "unit": "mmHg", "system": "http://unitsofmeasure.org", "code": "mm[Hg]"}}
                          for c, n, v in (("8480-6", "Systolic blood pressure", tensi[1]), ("8462-4", "Diastolic blood pressure", tensi[2]))]
        hasil.append(o)
    else:
        lewat.append("tensi")
    return hasil, lewat


def bangun(r, diagnosis=(), pemeriksaan=()):
    sumber = [patient(r), encounter(r)] + [condition(r, d) for d in diagnosis]
    lewat = []
    for m in pemeriksaan:
        o, l = observasi(r, m)
        sumber += o
        lewat += l
    return sumber, lewat


# ------------------------------------------------------------------ database (hanya membaca)
def tanya(sql):
    cmd = [os.environ.get("KHANZA_MYSQL", "C:/xampp/mysql/bin/mysql.exe"), "-u", os.environ.get("KHANZA_DB_USER", "root"),
           "--default-character-set=utf8mb4", "-B", "sik", "-e", sql]
    env = dict(os.environ, MYSQL_PWD=os.environ.get("KHANZA_DB_PASSWORD", ""))
    out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", env=env)
    if out.returncode:
        sys.exit("MySQL gagal: " + out.stderr.strip())
    baris = [b.split("\t") for b in out.stdout.rstrip("\n").split("\n")] if out.stdout.strip() else []
    if not baris:
        return []
    return [{k: (None if v == "NULL" else v) for k, v in zip(baris[0], b)} for b in baris[1:]]


def ambil(no_rawat):
    assert re.fullmatch(r"\d{4}/\d\d/\d\d/\d{6}", no_rawat), "format no_rawat salah"
    kunjungan = tanya(f"SELECT p.no_rkm_medis, p.nm_pasien, p.no_ktp, p.jk, p.tgl_lahir, p.alamat, p.no_tlp, r.no_rawat, "
                      f"r.tgl_registrasi, r.jam_reg, r.stts, r.status_lanjut, po.nm_poli, d.nm_dokter "
                      f"FROM reg_periksa r JOIN pasien p ON p.no_rkm_medis = r.no_rkm_medis "
                      f"JOIN poliklinik po ON po.kd_poli = r.kd_poli JOIN dokter d ON d.kd_dokter = r.kd_dokter "
                      f"WHERE r.no_rawat = '{no_rawat}'")
    if len(kunjungan) != 1:
        sys.exit(f"kunjungan {no_rawat} tidak ditemukan")
    diag = tanya(f"SELECT d.kd_penyakit, py.nm_penyakit FROM diagnosa_pasien d JOIN penyakit py ON py.kd_penyakit = d.kd_penyakit "
                 f"WHERE d.no_rawat = '{no_rawat}' AND d.status = 'Ralan' ORDER BY d.prioritas")
    periksa = tanya(f"SELECT tgl_perawatan, jam_rawat, suhu_tubuh, tensi, nadi, respirasi, tinggi, berat, spo2 "
                    f"FROM pemeriksaan_ralan WHERE no_rawat = '{no_rawat}'")
    return kunjungan[0], diag, periksa


# ------------------------------------------------------------------ baris uji dan pengujian
CONTOH_DIAGNOSIS = [{"kd_penyakit": "I10", "nm_penyakit": "Essential (primary) hypertension"}]
CONTOH_PEMERIKSAAN = [{"tgl_perawatan": "2026-12-15", "jam_rawat": "10:30:00", "suhu_tubuh": "36,8", "tensi": "130/85", "nadi": "78",
                       "respirasi": "18", "tinggi": "170", "berat": "65", "spo2": "98"}]


def uji():
    r = {"no_rkm_medis": "999999", "nm_pasien": "PASIEN CONTOH", "no_ktp": "", "jk": "P", "tgl_lahir": "1990-01-01", "alamat": "JL. CONTOH",
         "no_tlp": "0", "no_rawat": "2026/01/01/000001", "tgl_registrasi": "2026-01-01", "jam_reg": "08:05:00", "stts": "Sudah",
         "status_lanjut": "Ralan", "nm_poli": "Poliklinik Umum", "nm_dokter": "dr. Contoh"}
    sumber, lewat = bangun(r, CONTOH_DIAGNOSIS, CONTOH_PEMERIKSAAN)
    jenis = [s["resourceType"] for s in sumber]
    assert jenis == ["Patient", "Encounter", "Condition"] + ["Observation"] * 7, jenis
    assert lewat == []
    p, e, c = sumber[0], sumber[1], sumber[2]
    assert p["gender"] == "female" and p["birthDate"] == "1990-01-01"
    assert [i["system"] for i in p["identifier"]] == [SYS_MRN], "NIK kosong tidak boleh dibuatkan identifier"
    assert "telecom" not in p, "telepon bernilai 0 tidak boleh ikut"
    assert e["status"] == "finished" and e["period"]["start"] == "2026-01-01T08:05:00+07:00" and e["class"]["code"] == "AMB"
    assert e["subject"]["reference"] == "Patient/" + p["id"]
    assert c["encounter"]["reference"] == "Encounter/" + e["id"] and c["code"]["coding"][0]["code"] == "I10"
    obs = {o["code"]["coding"][0]["code"]: o for o in sumber[3:]}
    assert obs["8310-5"]["valueQuantity"]["value"] == 36.8, "koma desimal harus terbaca"
    bp = {x["code"]["coding"][0]["code"]: x["valueQuantity"]["value"] for x in obs["85354-9"]["component"]}
    assert bp == {"8480-6": 130.0, "8462-4": 85.0}
    assert rid("pasien", "999999") == rid("pasien", "999999") != rid("pasien", "999998")
    _, lewat = observasi(r, {"tgl_perawatan": "2026-01-01", "jam_rawat": "09:00:00", "suhu_tubuh": "", "tensi": "-", "nadi": "abc",
                             "respirasi": None, "tinggi": "", "berat": "", "spo2": ""})
    assert set(lewat) == {"suhu_tubuh", "tensi", "nadi", "respirasi", "tinggi", "berat", "spo2"}
    for kode, ok in (("Belum", "arrived"), ("Batal", "cancelled")):
        assert encounter(dict(r, stts=kode))["status"] == ok
    for salah in ({"stts": "Dirawat"}, {"status_lanjut": "Ranap"}):
        try:
            encounter(dict(r, **salah))
        except (ValueError, AssertionError):
            continue
        raise AssertionError(f"{salah} seharusnya ditolak")
    print("pengujian lolos")


def validasi(sumber):
    for s in sumber:
        req = urllib.request.Request(f"{HAPI}/{s['resourceType']}/$validate", data=json.dumps(s).encode(),
                                     headers={"Content-Type": "application/fhir+json", "Accept": "application/fhir+json"})
        try:
            with urllib.request.urlopen(req, timeout=90) as res:
                hasil = json.load(res)
        except urllib.error.HTTPError as ex:  # HAPI mengembalikan 4xx dengan OperationOutcome bila tidak valid
            hasil = json.load(ex)
        isu = hasil.get("issue", [])
        tingkat = {t: sum(i["severity"] == t for i in isu) for t in ("fatal", "error", "warning", "information")}
        print(f"{s['resourceType']:<12} {s['id'][:8]}  {tingkat}")
        for i in isu:
            if i["severity"] in ("fatal", "error", "warning"):
                print("   ", i["severity"], "|", i.get("diagnostics", "")[:200])


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if "--uji" in sys.argv:
        uji()
        sys.exit()
    if len(a) != 1:
        sys.exit(__doc__)
    r, diag, periksa = ambil(a[0])
    if "--contoh" in sys.argv:
        diag, periksa = CONTOH_DIAGNOSIS, CONTOH_PEMERIKSAAN
    sumber, lewat = bangun(r, diag, periksa)
    if lewat:
        print("kolom pemeriksaan dilewati (kosong atau bukan angka):", sorted(set(lewat)), file=sys.stderr)
    if "--simpan" in sys.argv:
        OUT.mkdir(parents=True, exist_ok=True)
        for s in sumber:
            nama = s["resourceType"].lower() + ("-" + s["code"]["coding"][0]["code"] if s["resourceType"] == "Observation" else "")
            (OUT / f"{nama}.json").write_text(json.dumps(s, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        print("ditulis ke", OUT, [s["resourceType"] for s in sumber])
    if "--validasi" in sys.argv:
        validasi(sumber)
    if "--simpan" not in sys.argv and "--validasi" not in sys.argv:
        print(json.dumps(sumber, indent=2, ensure_ascii=False))
