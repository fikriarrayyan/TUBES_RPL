
from flask import Flask
from sqlalchemy import text

from config import Config
from extensions import db
from routes import register_blueprints

from models import (
    User,
    Mahasiswa,
    Dosen,
    Admin,
    Jadwal,
    PengajuanKonsultasi,
    RiwayatKonsultasi,
    Notifikasi,
    AktivitasSistem
)

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

# Registrasi Blueprint Developer 3
register_blueprints(app)


@app.route("/")
def home():
    return """
    <h1>Selamat Datang di KonsulIn</h1>
    <p>Sistem Informasi Pengajuan dan Penjadwalan Konsultasi Akademik.</p>
    """


@app.route("/cek-database")
def cek_database():
    try:
        with db.engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return "Koneksi database KonsulIn berhasil!"

    except Exception as error:
        return f"Koneksi database gagal: {error}", 500


@app.route("/cek-model")
def cek_model():
    try:
        tabel = [
            User,
            Mahasiswa,
            Dosen,
            Admin,
            Jadwal,
            PengajuanKonsultasi,
            RiwayatKonsultasi,
            Notifikasi,
            AktivitasSistem
        ]

        hasil = []

        for model in tabel:
            jumlah = model.query.count()
            hasil.append(
                f"<li>{model.__tablename__}: {jumlah} data</li>"
            )

        return (
            "<h2>Pengujian Model KonsulIn Berhasil</h2>"
            "<ul>" + "".join(hasil) + "</ul>"
        )

    except Exception as error:
        return f"Pengujian gagal: {error}", 500


if __name__ == "__main__":
    app.run(debug=True)
