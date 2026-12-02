from flask import Blueprint, abort, redirect, render_template, url_for, flash
from flask_login import current_user, login_required

from extensions import db
from models import Notifikasi
from routes.konsultasi import siapkan_csrf, validasi_csrf

notifikasi_bp = Blueprint("notifikasi", __name__, url_prefix="/notifikasi")


@notifikasi_bp.route("/")
@login_required
def index():
    daftar_notifikasi = (
        Notifikasi.query
        .filter_by(id_user_penerima=current_user.id_user)
        .order_by(Notifikasi.waktu_kirim.desc(), Notifikasi.id_notifikasi.desc())
        .all()
    )
    return render_template(
        "notifikasi.html",
        daftar_notifikasi=daftar_notifikasi,
        csrf_token=siapkan_csrf(),
    )


@notifikasi_bp.route("/<int:id_notifikasi>/buka", methods=["POST"])
@login_required
def buka(id_notifikasi):
    validasi_csrf()
    item = Notifikasi.query.filter_by(
        id_notifikasi=id_notifikasi,
        id_user_penerima=current_user.id_user,
    ).first_or_404()

    if item.status_dibaca != "sudah_dibaca":
        item.status_dibaca = "sudah_dibaca"
        db.session.commit()

    if item.id_pengajuan:
        if current_user.role == "mahasiswa":
            return redirect(url_for("konsultasi.status"))
        if current_user.role == "dosen":
            return redirect(url_for("konsultasi.pengajuan_dosen"))

    return redirect(url_for("notifikasi.index"))


@notifikasi_bp.route("/baca-semua", methods=["POST"])
@login_required
def baca_semua():
    validasi_csrf()
    Notifikasi.query.filter_by(
        id_user_penerima=current_user.id_user,
        status_dibaca="belum_dibaca",
    ).update({"status_dibaca": "sudah_dibaca"}, synchronize_session=False)
    db.session.commit()
    flash("Semua notifikasi telah ditandai sudah dibaca.", "success")
    return redirect(url_for("notifikasi.index"))
