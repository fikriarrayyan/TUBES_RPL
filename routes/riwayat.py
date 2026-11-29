# TODO (Developer 3 - KF-07):
# Blueprint riwayat konsultasi masih berupa placeholder.
# Implementasi daftar riwayat dan detail konsultasi
# akan dilanjutkan pada tahap pengembangan KF-07.
# Belum merupakan fitur yang berfungsi secara lengkap.
from flask import Blueprint

riwayat_bp = Blueprint(
    "riwayat",
    __name__,
    url_prefix="/riwayat"
)


@riwayat_bp.route("/")
def index():
    return "Modul Riwayat Konsultasi KonsulIn"