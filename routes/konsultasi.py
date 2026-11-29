from flask import Blueprint

konsultasi_bp = Blueprint(
    "konsultasi",
    __name__,
    url_prefix="/konsultasi"
)


@konsultasi_bp.route("/")
def index():
    return "Modul Konsultasi Akademik KonsulIn"