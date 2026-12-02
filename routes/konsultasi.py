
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
from sqlalchemy import exists

from extensions import db

from models import (
    User,
    Mahasiswa,
    Dosen,
    Jadwal,
    PengajuanKonsultasi
)

from services.konsultasi_service import (
    ajukan_konsultasi,
    tolak_pengajuan_konsultasi,
    setujui_pengajuan_konsultasi,
    tawarkan_jadwal_alternatif,
    selesaikan_konsultasi
)


konsultasi_bp = Blueprint(
    "konsultasi",
    __name__,
    url_prefix="/konsultasi"
)


# =====================================================
# VALIDASI HAK AKSES MAHASISWA
# =====================================================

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


# =====================================================
# VALIDASI HAK AKSES DOSEN
# =====================================================

def validasi_dosen():

    if (
        current_user.role != "dosen"
        or current_user.status_akun != "aktif"
    ):
        abort(403)

    dosen = db.session.get(
        Dosen,
        current_user.id_user
    )

    if not dosen:
        abort(403)

    return dosen


# =====================================================
# VALIDASI CSRF
# =====================================================

def validasi_csrf():

    token_form = request.form.get(
        "csrf_token",
        ""
    )

    token_session = session.get(
        "csrf_konsultasi",
        ""
    )

    if not token_form or not token_session:
        abort(400)

    if not compare_digest(
        token_form.encode("utf-8"),
        token_session.encode("utf-8")
    ):
        abort(400)


def siapkan_csrf():

    if "csrf_konsultasi" not in session:
        session["csrf_konsultasi"] = token_urlsafe(32)

    return session["csrf_konsultasi"]


# =====================================================
# HALAMAN UTAMA KONSULTASI
# =====================================================

@konsultasi_bp.route("/")
@login_required
def index():
    if current_user.role == "mahasiswa":
        validasi_mahasiswa()
        return redirect(url_for("konsultasi.status"))
    if current_user.role == "dosen":
        validasi_dosen()
        return redirect(url_for("konsultasi.pengajuan_dosen"))
    abort(403)


# =====================================================
# KF-05 - PENGAJUAN KONSULTASI MAHASISWA
# =====================================================

@konsultasi_bp.route(
    "/pengajuan",
    methods=["GET", "POST"]
)
@login_required
def pengajuan():

    mahasiswa = validasi_mahasiswa()

    csrf_token = siapkan_csrf()

    # Memproses pengajuan mahasiswa
    if request.method == "POST":

        validasi_csrf()

        id_jadwal = request.form.get(
            "id_jadwal",
            type=int
        )

        topik = request.form.get(
            "topik",
            ""
        )

        keterangan = request.form.get(
            "keterangan",
            ""
        )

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

            flash(
                hasil["pesan"],
                "success"
            )

            return redirect(
                url_for("konsultasi.status")
            )

        flash(
            hasil["pesan"],
            "error"
        )

        return redirect(
            url_for("konsultasi.pengajuan")
        )

    # Waktu sekarang dalam WITA
    zona_wita = ZoneInfo("Asia/Makassar")
    sekarang = datetime.now(zona_wita)

    # Mengambil daftar dosen aktif
    daftar_dosen = db.session.query(
        Dosen,
        User
    ).join(
        User,
        Dosen.id_user == User.id_user
    ).filter(
        User.role == "dosen",
        User.status_akun == "aktif"
    ).order_by(
        User.nama.asc()
    ).all()

    # Mengambil jadwal yang tersedia
    daftar_jadwal = db.session.query(
        Jadwal,
        Dosen,
        User
    ).join(
        Dosen,
        Jadwal.id_dosen == Dosen.id_user
    ).join(
        User,
        Dosen.id_user == User.id_user
    ).filter(
        Jadwal.status_jadwal == "tersedia",
        User.role == "dosen",
        User.status_akun == "aktif",
        ~exists().where(
            PengajuanKonsultasi.id_jadwal_aktif
            == Jadwal.id_jadwal
        )
    ).order_by(
        Jadwal.tanggal.asc(),
        Jadwal.jam_mulai.asc()
    ).all()

    jadwal_tersedia = []

    for jadwal, dosen, akun_dosen in daftar_jadwal:

        waktu_jadwal = datetime.combine(
            jadwal.tanggal,
            jadwal.jam_mulai
        ).replace(tzinfo=zona_wita)

        if waktu_jadwal > sekarang:

            jadwal_tersedia.append({
                "id_jadwal": jadwal.id_jadwal,
                "id_dosen": dosen.id_user,
                "nama_dosen": akun_dosen.nama,
                "nidn": dosen.nidn,
                "bidang_keahlian": dosen.bidang_keahlian,
                "tanggal": jadwal.tanggal,
                "jam_mulai": jadwal.jam_mulai,
                "jam_selesai": jadwal.jam_selesai,
                "lokasi": jadwal.lokasi
            })

    return render_template(
        "konsultasi/pengajuan.html",
        mahasiswa=mahasiswa,
        daftar_dosen=daftar_dosen,
        daftar_jadwal=jadwal_tersedia,
        csrf_token=csrf_token
    )


# =====================================================
# KF-06 - STATUS PENGAJUAN MAHASISWA
# =====================================================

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
        PengajuanKonsultasi.id_jadwal == Jadwal.id_jadwal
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


# =====================================================
# DAFTAR PENGAJUAN KONSULTASI DOSEN
# =====================================================

@konsultasi_bp.route("/pengajuan-dosen")
@login_required
def pengajuan_dosen():

    dosen = validasi_dosen()

    csrf_token = siapkan_csrf()

    daftar_pengajuan = db.session.query(
        PengajuanKonsultasi,
        Jadwal,
        User
    ).join(
        Jadwal,
        PengajuanKonsultasi.id_jadwal == Jadwal.id_jadwal
    ).join(
        User,
        PengajuanKonsultasi.id_mahasiswa == User.id_user
    ).filter(
        Jadwal.id_dosen == dosen.id_user
    ).order_by(
        PengajuanKonsultasi.tanggal_pengajuan.desc()
    ).all()

    return render_template(
        "konsultasi/pengajuan_dosen.html",
        dosen=dosen,
        daftar_pengajuan=daftar_pengajuan,
        csrf_token=csrf_token
    )


# =====================================================
# PENOLAKAN PENGAJUAN KONSULTASI OLEH DOSEN
# =====================================================

@konsultasi_bp.route(
    "/pengajuan/<int:id_pengajuan>/tolak",
    methods=["POST"]
)
@login_required
def tolak_pengajuan(id_pengajuan):

    dosen = validasi_dosen()

    validasi_csrf()

    hasil = tolak_pengajuan_konsultasi(
        id_pengajuan=id_pengajuan,
        id_dosen=dosen.id_user
    )

    if hasil["berhasil"]:

        flash(
            hasil["pesan"],
            "success"
        )

    else:

        flash(
            hasil["pesan"],
            "error"
        )

    return redirect(
        url_for("konsultasi.pengajuan_dosen")
    )


# =====================================================
# PERSETUJUAN PENGAJUAN OLEH DOSEN
# =====================================================
@konsultasi_bp.route("/pengajuan/<int:id_pengajuan>/setujui", methods=["POST"])
@login_required
def setujui_pengajuan(id_pengajuan):
    dosen = validasi_dosen()
    validasi_csrf()
    hasil = setujui_pengajuan_konsultasi(id_pengajuan, dosen.id_user)
    flash(hasil["pesan"], "success" if hasil["berhasil"] else "error")
    return redirect(url_for("konsultasi.pengajuan_dosen"))


# =====================================================
# PENAWARAN JADWAL ALTERNATIF OLEH DOSEN
# =====================================================
@konsultasi_bp.route("/pengajuan/<int:id_pengajuan>/alternatif", methods=["POST"])
@login_required
def alternatif_pengajuan(id_pengajuan):
    dosen = validasi_dosen()
    validasi_csrf()
    nilai_waktu = request.form.get("jadwal_alternatif", "").strip()
    catatan = request.form.get("catatan_dosen", "").strip()
    try:
        waktu = datetime.strptime(nilai_waktu, "%Y-%m-%dT%H:%M")
    except ValueError:
        flash("Tanggal dan waktu alternatif wajib diisi dengan benar.", "error")
        return redirect(url_for("konsultasi.pengajuan_dosen"))

    hasil = tawarkan_jadwal_alternatif(
        id_pengajuan=id_pengajuan,
        id_dosen=dosen.id_user,
        jadwal_alternatif=waktu,
        catatan=catatan,
    )
    flash(hasil["pesan"], "success" if hasil["berhasil"] else "error")
    return redirect(url_for("konsultasi.pengajuan_dosen"))


# =====================================================
# PENYELESAIAN KONSULTASI OLEH DOSEN
# =====================================================
@konsultasi_bp.route("/pengajuan/<int:id_pengajuan>/selesai", methods=["POST"])
@login_required
def selesaikan_pengajuan(id_pengajuan):
    dosen = validasi_dosen()
    validasi_csrf()
    catatan = request.form.get("catatan_dosen", "").strip()
    hasil = selesaikan_konsultasi(
        id_pengajuan=id_pengajuan,
        id_dosen=dosen.id_user,
        catatan=catatan,
    )
    flash(hasil["pesan"], "success" if hasil["berhasil"] else "error")
    return redirect(url_for("konsultasi.pengajuan_dosen"))
