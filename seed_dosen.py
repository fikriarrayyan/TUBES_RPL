from datetime import date, time
from app import app
from extensions import db
from models import User, Dosen, Jadwal

DATA_DOSEN = [
    ("Ilham Julian Efendi, S.T., M.T.", "ilham.efendi@uho.ac.id", "0015078801", "Rekayasa Perangkat Lunak", "Ruang Dosen Ilkom Lt. 2"),
    ("Dr. Andi Tenriawaru, S.Si., M.Si.", "andi.tenri@uho.ac.id", "0022048502", "Kecerdasan Buatan & Data Mining", "Lab Komputasi Cerdas FMIPA"),
    ("La Ode Muhammad Bakti, S.Kom., M.Kom.", "bakti.ilkom@uho.ac.id", "0011099003", "Sistem Informasi & Basis Data", "Ruang Konsultasi Ilkom"),
]

SLOT_WAJIB = [
    (date(2026, 12, 4), time(9, 0), time(11, 0)),
    (date(2026, 12, 5), time(13, 30), time(15, 0)),
]

with app.app_context():
    lokasi_map = {}
    for nama, email, nidn, bidang, lokasi in DATA_DOSEN:
        user = User.query.filter_by(email=email).first()
        if not user:
            user = User(nama=nama, email=email, role="dosen", status_akun="aktif")
            user.set_password("Dosen123!")
            db.session.add(user)
            db.session.flush()

        dosen = db.session.get(Dosen, user.id_user)
        if not dosen:
            dosen = Dosen(id_user=user.id_user, nidn=nidn, bidang_keahlian=bidang)
            db.session.add(dosen)
            db.session.flush()

        lokasi_map[dosen.id_user] = lokasi

    semua_dosen = Dosen.query.all()
    ditambahkan = 0

    for dosen in semua_dosen:
        lokasi = lokasi_map.get(dosen.id_user, "Ruang Dosen Teknik Informatika")
        for tgl, mulai, selesai in SLOT_WAJIB:
            sudah_ada = Jadwal.query.filter_by(
                id_dosen=dosen.id_user,
                tanggal=tgl,
                jam_mulai=mulai,
            ).first()
            if not sudah_ada:
                db.session.add(
                    Jadwal(
                        id_dosen=dosen.id_user,
                        tanggal=tgl,
                        jam_mulai=mulai,
                        jam_selesai=selesai,
                        lokasi=lokasi,
                        status_jadwal="tersedia",
                    )
                )
                ditambahkan += 1

    db.session.commit()
    print(f"OK: {len(semua_dosen)} dosen aktif terverifikasi, {ditambahkan} slot jadwal baru (4-5 Des 2026) ditambahkan tanpa duplikat.")
