from datetime import date, time, timedelta
from app import app
from extensions import db
from models import User, Dosen, Jadwal

DATA_DOSEN = [
    ("Ilham Julian Efendi, S.T., M.T.", "ilham.efendi@uho.ac.id", "0015078801", "Rekayasa Perangkat Lunak", "Ruang Dosen Ilkom Lt. 2"),
    ("Dr. Andi Tenriawaru, S.Si., M.Si.", "andi.tenri@uho.ac.id", "0022048502", "Kecerdasan Buatan & Data Mining", "Lab Komputasi Cerdas FMIPA"),
    ("La Ode Muhammad Bakti, S.Kom., M.Kom.", "bakti.ilkom@uho.ac.id", "0011099003", "Sistem Informasi & Basis Data", "Ruang Konsultasi Ilkom"),
]

with app.app_context():
    for i, (nama, email, nidn, bidang, lokasi) in enumerate(DATA_DOSEN):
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

        if Jadwal.query.filter_by(id_dosen=dosen.id_user).count() == 0:
            db.session.add_all([
                Jadwal(
                    id_dosen=dosen.id_user,
                    tanggal=date.today() + timedelta(days=i + 1),
                    jam_mulai=time(9, 0),
                    jam_selesai=time(10, 30),
                    lokasi=lokasi,
                    status_jadwal="tersedia",
                ),
                Jadwal(
                    id_dosen=dosen.id_user,
                    tanggal=date.today() + timedelta(days=i + 2),
                    jam_mulai=time(13, 30),
                    jam_selesai=time(15, 0),
                    lokasi=lokasi,
                    status_jadwal="tersedia",
                ),
            ])

    db.session.commit()
    print("OK 4: 3 Dosen aktif dan 6 Slot Jadwal tersimpan ke database!")
