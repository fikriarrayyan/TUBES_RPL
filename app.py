from flask import Flask
from sqlalchemy import text

from config import Config
from extensions import db, login_manager

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
login_manager.init_app(app)

from models import user, mahasiswa  # noqa: F401
from routes.auth import auth
app.register_blueprint(auth)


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


if __name__ == "__main__":
    app.run(debug=True)
