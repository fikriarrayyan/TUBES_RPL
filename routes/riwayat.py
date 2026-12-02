from flask import Blueprint, abort, render_template
from flask_login import current_user, login_required

from extensions import db
from models import (
    Dosen,
    Jadwal,
    Mahasiswa,
    PengajuanKonsultasi,
    RiwayatKonsultasi,
    User,
)

riwayat_bp = Blueprint("riwayat", __name__, url_prefix="/riwayat")


@riwayat_bp.route("/")
@login_required
def index():
    if current_user.role not in ("mahasiswa", "dosen"):
        abort(403)

    # Aliased User diperlukan karena query menampilkan akun dosen dan mahasiswa.
    from sqlalchemy.orm import aliased
    akun_dosen = aliased(User)
    akun_mahasiswa = aliased(User)
    query = (
        db.session.query(
            RiwayatKonsultasi,
            PengajuanKonsultasi,
            Jadwal,
            akun_dosen,
            akun_mahasiswa,
        )
        .join(PengajuanKonsultasi, RiwayatKonsultasi.id_pengajuan == PengajuanKonsultasi.id_pengajuan)
        .join(Jadwal, PengajuanKonsultasi.id_jadwal == Jadwal.id_jadwal)
        .join(akun_dosen, Jadwal.id_dosen == akun_dosen.id_user)
        .join(akun_mahasiswa, PengajuanKonsultasi.id_mahasiswa == akun_mahasiswa.id_user)
    )

    if current_user.role == "mahasiswa":
        query = query.filter(PengajuanKonsultasi.id_mahasiswa == current_user.id_user)
    else:
        query = query.filter(Jadwal.id_dosen == current_user.id_user)

    daftar_riwayat = query.order_by(
        RiwayatKonsultasi.tanggal_konsultasi.desc(),
        RiwayatKonsultasi.id_riwayat.desc(),
    ).all()

    return render_template("riwayat.html", daftar_riwayat=daftar_riwayat)
