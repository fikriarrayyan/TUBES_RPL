from flask import Blueprint

riwayat_bp = Blueprint(
    "riwayat",
    __name__,
    url_prefix="/riwayat"
)


@riwayat_bp.route("/")
def index():
    return "Modul Riwayat Konsultasi KonsulIn"