from flask import Blueprint

notifikasi_bp = Blueprint(
    "notifikasi",
    __name__,
    url_prefix="/notifikasi"
)


@notifikasi_bp.route("/")
def index():
    return "Modul Notifikasi KonsulIn"