
from flask import Flask
from sqlalchemy import text

from config import Config
from extensions import db, login_manager

# Registrasi blueprint konsultasi, notifikasi, dan riwayat
from routes import register_blueprints


# Import model agar terdaftar pada metadata SQLAlchemy
from models import (
    User,
    Mahasiswa,
    Dosen,
    Admin,
    Jadwal,
    PengajuanKonsultasi,
    RiwayatKonsultasi,
    Notifikasi,
    AktivitasSistem,
)

# Blueprint autentikasi dari Marwa
from routes.auth import auth
from flask import redirect, url_for
from flask_login import current_user
from routes.account import account

# =====================================================
# INISIALISASI APLIKASI
# =====================================================

app = Flask(__name__)
app.config.from_object(Config)


# =====================================================
# INISIALISASI DATABASE DAN FLASK-LOGIN
# =====================================================

db.init_app(app)
login_manager.init_app(app)

# Halaman login untuk pengguna yang belum masuk
login_manager.login_view = "auth.login"
login_manager.login_message = "Silakan login terlebih dahulu."


# =====================================================
# REGISTRASI BLUEPRINT
# =====================================================

# Autentikasi
app.register_blueprint(auth)
app.register_blueprint(account)

# Konsultasi, notifikasi, dan riwayat
register_blueprints(app)
@app.after_request
def no_cache(r):
    r.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    r.headers["Pragma"] = "no-cache"
    r.headers["Expires"] = "0"
    return r


# =====================================================
# FLASK-LOGIN: MEMUAT DATA PENGGUNA
# =====================================================

@login_manager.user_loader
def load_user(user_id):
    try:
        id_user = int(user_id)
    except (TypeError, ValueError):
        return None

    user = db.session.get(User, id_user)

    if user is None or user.status_akun != "aktif":
        return None

    return user


# =====================================================
# HALAMAN UTAMA
# =====================================================

@app.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for("auth.dashboard"))
    return redirect(url_for("auth.login"))


# =====================================================
# PENGUJIAN KONEKSI DATABASE
# =====================================================

@app.route("/cek-database")
def cek_database():
    if not app.debug:
        return "Not Found", 404

    try:
        with db.engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return "Koneksi database KonsulIn berhasil!"

    except Exception:
        app.logger.exception("Koneksi database gagal")
        return "Koneksi database gagal.", 500


# =====================================================
# PENGUJIAN MODEL DATABASE
# =====================================================

@app.route("/cek-model")
def cek_model():
    if not app.debug:
        return "Not Found", 404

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
            AktivitasSistem,
        ]

        hasil = []

        for model in tabel:
            jumlah = model.query.count()

            hasil.append(
                f"<li>{model.__tablename__}: "
                f"{jumlah} data</li>"
            )

        return (
            "<h2>Pengujian Model KonsulIn Berhasil</h2>"
            "<ul>" + "".join(hasil) + "</ul>"
        )

    except Exception:
        app.logger.exception("Pengujian model gagal")
        return "Pengujian model gagal.", 500


# =====================================================
# MENJALANKAN APLIKASI
# =====================================================

if __name__ == "__main__":
    app.run(debug=True)
