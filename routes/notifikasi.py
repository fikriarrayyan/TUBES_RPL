# TODO (Developer 3 - KF-12):
# Blueprint notifikasi masih berupa placeholder.
# Implementasi halaman, daftar notifikasi, dan status baca
# akan dilanjutkan pada tahap pengembangan KF-12.
# Belum merupakan fitur yang berfungsi secara lengkap.
from flask import Blueprint

notifikasi_bp = Blueprint(
    "notifikasi",
    __name__,
    url_prefix="/notifikasi"
)


@notifikasi_bp.route("/")
def index():
    return "Modul Notifikasi KonsulIn"