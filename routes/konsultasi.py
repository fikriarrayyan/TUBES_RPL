
from datetime import datetime
from zoneinfo import ZoneInfo
from secrets import token_urlsafe, compare_digest

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    abort,
    session
)

from flask_login import login_required, current_user

from extensions import db
from models import (
    User,
    Mahasiswa,
    Jadwal,
    PengajuanKonsultasi
)

from services.konsultasi_service import ajukan_konsultasi


konsultasi_bp = Blueprint(
    "konsultasi",
    __name__,
    url_prefix="/konsultasi"
)


# Validasi hak akses mahasiswa
def validasi_mahasiswa():
    if (
        current_user.role != "mahasiswa"
        or current_user.status_akun != "aktif"
    ):
        abort(403)

    mahasiswa = db.session.get(
        Mahasiswa,
        current_user.id_user
    )

    if not mahasiswa:
        abort(403)

    return mahasiswa


# Halaman utama modul konsultasi
@konsultasi_bp.route("/")
@login_required
def index():
    return redirect(url_for("konsultasi.status"))


# KF-05 - Pengajuan konsultasi
@konsultasi_bp.route(
    "/pengajuan",
    methods=["GET", "POST"]
)
@login_required
def pengajuan():
    mahasiswa = validasi_mahasiswa()

    if mahasiswa.id_dosen_pa is None:
        flash("Anda belum memiliki dosen PA.", "error")
        return redirect(url_for("konsultasi.status"))

    dosen_pa = db.session.get(
        User,
        mahasiswa.id_dosen_pa
    )

    if (
        not dosen_pa
        or dosen_pa.role != "dosen"
        or dosen_pa.status_akun != "aktif"
    ):
        flash("Dosen PA tidak aktif.", "error")
        return redirect(url_for("konsultasi.status"))

    # Perlindungan CSRF
    if "csrf_konsultasi" not in session:
        session["csrf_konsultasi"] = token_urlsafe(32)

    # Memproses formulir pengajuan
    if request.method == "POST":
        token = request.form.get("csrf_token", "")

        if not compare_digest(
            token.encode("utf-8"),
            session["csrf_konsultasi"].encode("utf-8")
        ):
            abort(400)

        id_jadwal = request.form.get(
            "id_jadwal",
            type=int
        )

        topik = request.form.get("topik", "")
        keterangan = request.form.get("keterangan", "")

        if not id_jadwal or id_jadwal <= 0:
            flash(
                "Silakan memilih jadwal konsultasi.",
                "error"
            )

            return redirect(
                url_for("konsultasi.pengajuan")
            )

        hasil = ajukan_konsultasi(
            id_mahasiswa=mahasiswa.id_user,
            id_jadwal=id_jadwal,
            topik=topik,
            keterangan=keterangan
        )

        if hasil["berhasil"]:
            flash(hasil["pesan"], "success")
            return redirect(url_for("konsultasi.status"))

        flash(hasil["pesan"], "error")
        return redirect(url_for("konsultasi.pengajuan"))

    # Waktu sekarang dalam WITA
    zona_wita = ZoneInfo("Asia/Makassar")
    sekarang = datetime.now(zona_wita)

    # Mengambil jadwal dosen PA
    daftar_jadwal = Jadwal.query.filter_by(
        id_dosen=mahasiswa.id_dosen_pa,
        status_jadwal="tersedia"
    ).filter(
        ~db.exists().where(
            PengajuanKonsultasi.id_jadwal_aktif
            == Jadwal.id_jadwal
        )
    ).order_by(
        Jadwal.tanggal.asc(),
        Jadwal.jam_mulai.asc()
    ).all()

    # Menyaring jadwal yang belum berlalu
    jadwal_tersedia = [
        j for j in daftar_jadwal
        if datetime.combine(
            j.tanggal,
            j.jam_mulai
        ).replace(tzinfo=zona_wita) > sekarang
    ]

    return render_template(
        "konsultasi/pengajuan.html",
        mahasiswa=mahasiswa,
        dosen_pa=dosen_pa,
        daftar_jadwal=jadwal_tersedia,
        csrf_token=session["csrf_konsultasi"]
    )


# KF-06 - Status pengajuan konsultasi
@konsultasi_bp.route("/status")
@login_required
def status():
    mahasiswa = validasi_mahasiswa()

    daftar_pengajuan = db.session.query(
        PengajuanKonsultasi,
        Jadwal,
        User
    ).join(
        Jadwal,
        PengajuanKonsultasi.id_jadwal
        == Jadwal.id_jadwal
    ).join(
        User,
        Jadwal.id_dosen == User.id_user
    ).filter(
        PengajuanKonsultasi.id_mahasiswa
        == mahasiswa.id_user
    ).order_by(
        PengajuanKonsultasi.tanggal_pengajuan.desc()
    ).all()

    return render_template(
        "konsultasi/status.html",
        mahasiswa=mahasiswa,
        daftar_pengajuan=daftar_pengajuan
    )
