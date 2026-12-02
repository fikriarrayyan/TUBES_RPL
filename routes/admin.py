"""Modul Administrasi Sistem (Developer 2): Data Mahasiswa, Data Dosen, Akun, & Aktivitas."""

import re
from functools import wraps

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import or_

from extensions import db
from models import (
    AktivitasSistem,
    Dosen,
    Jadwal,
    Mahasiswa,
    PengajuanKonsultasi,
    User,
)
from utils.activity import catat_aktivitas
from utils.security import validate_csrf_token

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
KATA_SANDI_BAWAAN = "konsulin123"

ROLE_LABEL = {
    "mahasiswa": "Mahasiswa",
    "dosen": "Dosen",
    "admin": "Admin",
}


def admin_required(view):
    """Pembatas akses: hanya admin aktif yang boleh mengakses rute administrasi."""
    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        if current_user.role != "admin":
            flash("Anda tidak memiliki akses ke halaman administrasi ini.", "danger")
            return redirect(url_for("auth.dashboard"))
        return view(*args, **kwargs)

    return wrapped


def _page_dari_request():
    try:
        return max(1, int(request.args.get("hal", "1")))
    except (TypeError, ValueError):
        return 1


@admin_bp.route("")
@admin_bp.route("/")
@admin_required
def index():
    return redirect(url_for("admin.mahasiswa"))


# --------------------------------------------------------------------------
# Kelola Data Mahasiswa
# --------------------------------------------------------------------------
@admin_bp.route("/mahasiswa")
@admin_required
def mahasiswa():
    q = request.args.get("q", "").strip()
    angkatan = request.args.get("angkatan", "").strip()

    query = Mahasiswa.query.join(Mahasiswa.user)
    if q:
        pola = f"%{q}%"
        query = query.filter(
            or_(User.nama.like(pola), User.email.like(pola), Mahasiswa.nim.like(pola))
        )
    if angkatan.isdigit():
        query = query.filter(Mahasiswa.angkatan == int(angkatan))

    data = query.order_by(Mahasiswa.nim).paginate(
        page=_page_dari_request(), per_page=10, error_out=False
    )

    daftar_angkatan = [
        a[0]
        for a in db.session.query(Mahasiswa.angkatan)
        .distinct()
        .order_by(Mahasiswa.angkatan.desc())
        .all()
    ]

    return render_template(
        "admin/mahasiswa.html",
        data=data,
        daftar_angkatan=daftar_angkatan,
        q=q,
        angkatan=angkatan,
        halaman_aktif="mahasiswa",
    )


@admin_bp.route("/mahasiswa/tambah", methods=["GET", "POST"])
@admin_required
def mahasiswa_tambah():
    if request.method == "POST":
        validate_csrf_token()
        hasil, pesan = _simpan_mahasiswa(None)
        if hasil:
            flash(pesan, "success")
            return redirect(url_for("admin.mahasiswa"))
        flash(pesan, "danger")

    return render_template(
        "admin/mahasiswa_form.html",
        item=None,
        halaman_aktif="mahasiswa",
    )


@admin_bp.route("/mahasiswa/<int:id_user>/edit", methods=["GET", "POST"])
@admin_required
def mahasiswa_edit(id_user):
    item = db.get_or_404(Mahasiswa, id_user)

    if request.method == "POST":
        validate_csrf_token()
        hasil, pesan = _simpan_mahasiswa(item)
        if hasil:
            flash(pesan, "success")
            return redirect(url_for("admin.mahasiswa"))
        flash(pesan, "danger")

    return render_template(
        "admin/mahasiswa_form.html",
        item=item,
        halaman_aktif="mahasiswa",
    )


def _simpan_mahasiswa(item):
    nama = request.form.get("nama", "").strip()
    email = request.form.get("email", "").strip().lower()
    nim = request.form.get("nim", "").strip()
    angkatan = request.form.get("angkatan", "").strip()
    password = request.form.get("password", "")

    errors = []
    if len(nama) < 3:
        errors.append("Nama minimal 3 karakter.")
    if not EMAIL_RE.match(email):
        errors.append("Format email tidak valid.")
    if not re.fullmatch(r"[A-Za-z0-9]{3,30}", nim):
        errors.append("Format NIM tidak valid (huruf/angka, 3–30 karakter).")
    if not (angkatan.isdigit() and len(angkatan) == 4):
        errors.append("Angkatan harus 4 digit (contoh: 2024).")
    if password and len(password) < 6:
        errors.append("Kata sandi minimal 6 karakter.")

    if not errors:
        email_ada = User.query.filter(
            User.email == email,
            User.id_user != (item.user.id_user if item else 0),
        ).first()
        if email_ada:
            errors.append("Alamat email sudah dipakai akun lain.")

        nim_ada = Mahasiswa.query.filter(
            Mahasiswa.nim == nim,
            Mahasiswa.id_user != (item.id_user if item else 0),
        ).first()
        if nim_ada:
            errors.append("NIM sudah terdaftar.")

    if errors:
        return False, "; ".join(errors)

    if item is None:
        user = User(
            nama=nama,
            email=email,
            role="mahasiswa",
            status_akun="aktif",
        )
        user.set_password(password or KATA_SANDI_BAWAAN)
        db.session.add(user)
        db.session.flush()
        item = Mahasiswa(
            id_user=user.id_user,
            nim=nim,
            angkatan=int(angkatan),
        )
        db.session.add(item)
        aksi = "tambah"
        detail = f"Menambahkan mahasiswa {nama} (NIM {nim})."
    else:
        item.user.nama = nama
        item.user.email = email
        if password:
            item.user.set_password(password)
        item.nim = nim
        item.angkatan = int(angkatan)
        aksi = "ubah"
        detail = f"Mengubah data mahasiswa {nama} (NIM {nim})."

    catat_aktivitas(current_user, f"Kelola Mahasiswa: {aksi}", detail)
    db.session.commit()
    return True, f"Data mahasiswa {nama} berhasil {'ditambahkan' if aksi == 'tambah' else 'diperbarui'}."


@admin_bp.route("/mahasiswa/<int:id_user>/hapus", methods=["POST"])
@admin_required
def mahasiswa_hapus(id_user):
    validate_csrf_token()
    item = db.get_or_404(Mahasiswa, id_user)

    ada_pengajuan = (
        db.session.query(PengajuanKonsultasi.id_pengajuan)
        .filter_by(id_mahasiswa=item.id_user)
        .first()
    )
    if ada_pengajuan:
        flash(
            "Data mahasiswa tidak dapat dihapus karena memiliki riwayat pengajuan konsultasi. "
            "Nonaktifkan akunnya melalui menu Akun Pengguna jika diperlukan.",
            "danger",
        )
        return redirect(url_for("admin.mahasiswa"))

    nama = item.user.nama
    nim = item.nim
    db.session.delete(item.user)
    catat_aktivitas(
        current_user,
        "Kelola Mahasiswa: hapus",
        f"Menghapus mahasiswa {nama} (NIM {nim}).",
    )
    db.session.commit()
    flash(f"Data mahasiswa {nama} (NIM {nim}) berhasil dihapus.", "success")
    return redirect(url_for("admin.mahasiswa"))


# --------------------------------------------------------------------------
# Kelola Data Dosen
# --------------------------------------------------------------------------
@admin_bp.route("/dosen")
@admin_required
def dosen():
    q = request.args.get("q", "").strip()

    query = Dosen.query.join(Dosen.user)
    if q:
        pola = f"%{q}%"
        query = query.filter(
            or_(
                User.nama.like(pola),
                User.email.like(pola),
                Dosen.nidn.like(pola),
                Dosen.bidang_keahlian.like(pola),
            )
        )

    data = query.order_by(User.nama).paginate(
        page=_page_dari_request(), per_page=10, error_out=False
    )

    return render_template(
        "admin/dosen.html",
        data=data,
        q=q,
        halaman_aktif="dosen",
    )


@admin_bp.route("/dosen/tambah", methods=["GET", "POST"])
@admin_required
def dosen_tambah():
    if request.method == "POST":
        validate_csrf_token()
        hasil, pesan = _simpan_dosen(None)
        if hasil:
            flash(pesan, "success")
            return redirect(url_for("admin.dosen"))
        flash(pesan, "danger")

    return render_template("admin/dosen_form.html", item=None, halaman_aktif="dosen")


@admin_bp.route("/dosen/<int:id_user>/edit", methods=["GET", "POST"])
@admin_required
def dosen_edit(id_user):
    item = db.get_or_404(Dosen, id_user)

    if request.method == "POST":
        validate_csrf_token()
        hasil, pesan = _simpan_dosen(item)
        if hasil:
            flash(pesan, "success")
            return redirect(url_for("admin.dosen"))
        flash(pesan, "danger")

    return render_template("admin/dosen_form.html", item=item, halaman_aktif="dosen")


def _simpan_dosen(item):
    nama = request.form.get("nama", "").strip()
    email = request.form.get("email", "").strip().lower()
    nidn = request.form.get("nidn", "").strip()
    bidang_keahlian = request.form.get("bidang_keahlian", "").strip()
    password = request.form.get("password", "")

    errors = []
    if len(nama) < 3:
        errors.append("Nama minimal 3 karakter.")
    if not EMAIL_RE.match(email):
        errors.append("Format email tidak valid.")
    if not re.fullmatch(r"[A-Za-z0-9\s.-]{5,30}", nidn):
        errors.append("Format NIDN tidak valid (5–30 karakter).")
    if password and len(password) < 6:
        errors.append("Kata sandi minimal 6 karakter.")

    if not errors:
        email_ada = User.query.filter(
            User.email == email,
            User.id_user != (item.user.id_user if item else 0),
        ).first()
        if email_ada:
            errors.append("Alamat email sudah dipakai akun lain.")

        nidn_ada = Dosen.query.filter(
            Dosen.nidn == nidn,
            Dosen.id_user != (item.id_user if item else 0),
        ).first()
        if nidn_ada:
            errors.append("NIDN sudah terdaftar.")

    if errors:
        return False, "; ".join(errors)

    if item is None:
        user = User(
            nama=nama,
            email=email,
            role="dosen",
            status_akun="aktif",
        )
        user.set_password(password or KATA_SANDI_BAWAAN)
        db.session.add(user)
        db.session.flush()
        item = Dosen(
            id_user=user.id_user,
            nidn=nidn,
            bidang_keahlian=bidang_keahlian or None,
        )
        db.session.add(item)
        aksi = "tambah"
        detail = f"Menambahkan dosen {nama} (NIDN {nidn})."
    else:
        item.user.nama = nama
        item.user.email = email
        if password:
            item.user.set_password(password)
        item.nidn = nidn
        item.bidang_keahlian = bidang_keahlian or None
        aksi = "ubah"
        detail = f"Mengubah data dosen {nama} (NIDN {nidn})."

    catat_aktivitas(current_user, f"Kelola Dosen: {aksi}", detail)
    db.session.commit()
    return True, f"Data dosen {nama} berhasil {'ditambahkan' if aksi == 'tambah' else 'diperbarui'}."


@admin_bp.route("/dosen/<int:id_user>/hapus", methods=["POST"])
@admin_required
def dosen_hapus(id_user):
    validate_csrf_token()
    item = db.get_or_404(Dosen, id_user)

    ada_jadwal = (
        db.session.query(Jadwal.id_jadwal)
        .filter_by(id_dosen=item.id_user)
        .first()
    )
    if ada_jadwal:
        flash(
            "Data dosen tidak dapat dihapus karena masih memiliki slot jadwal konsultasi. "
            "Nonaktifkan akunnya melalui menu Akun Pengguna jika diperlukan.",
            "danger",
        )
        return redirect(url_for("admin.dosen"))

    nama = item.user.nama
    nidn = item.nidn
    db.session.delete(item.user)
    catat_aktivitas(
        current_user,
        "Kelola Dosen: hapus",
        f"Menghapus dosen {nama} (NIDN {nidn}).",
    )
    db.session.commit()
    flash(f"Data dosen {nama} (NIDN {nidn}) berhasil dihapus.", "success")
    return redirect(url_for("admin.dosen"))


# --------------------------------------------------------------------------
# Kelola Akun Pengguna & Monitoring Aktivitas
# --------------------------------------------------------------------------
@admin_bp.route("/akun")
@admin_required
def akun():
    q = request.args.get("q", "").strip()
    role = request.args.get("role", "").strip().lower()

    query = User.query
    if q:
        pola = f"%{q}%"
        query = query.filter(or_(User.nama.like(pola), User.email.like(pola)))
    if role in ("mahasiswa", "dosen", "admin"):
        query = query.filter(User.role == role)

    data = query.order_by(User.id_user.desc()).paginate(
        page=_page_dari_request(), per_page=12, error_out=False
    )

    return render_template(
        "admin/akun.html",
        data=data,
        q=q,
        role=role,
        role_label=ROLE_LABEL,
        halaman_aktif="akun",
    )


@admin_bp.route("/akun/<int:id_user>/status", methods=["POST"])
@admin_required
def akun_toggle_status(id_user):
    validate_csrf_token()
    user = db.get_or_404(User, id_user)

    if user.id_user == current_user.id_user:
        flash("Anda tidak dapat menonaktifkan akun sendiri.", "warning")
        return redirect(url_for("admin.akun"))

    if user.status_akun == "aktif":
        user.status_akun = "nonaktif"
        teks = "dinonaktifkan"
    else:
        user.status_akun = "aktif"
        teks = "diaktifkan kembali"

    catat_aktivitas(
        current_user,
        "Kelola Akun: ubah status",
        f"Akun {user.nama} ({user.email}) {teks}.",
    )
    db.session.commit()
    flash(f"Akun {user.nama} berhasil {teks}.", "success")
    return redirect(url_for("admin.akun"))


@admin_bp.route("/aktivitas")
@admin_required
def aktivitas():
    q = request.args.get("q", "").strip()

    query = AktivitasSistem.query
    if q:
        pola = f"%{q}%"
        query = query.filter(
            or_(AktivitasSistem.aktivitas.like(pola), AktivitasSistem.detail.like(pola))
        )

    data = query.order_by(
        AktivitasSistem.waktu_aktivitas.desc(),
        AktivitasSistem.id_aktivitas.desc(),
    ).paginate(page=_page_dari_request(), per_page=20, error_out=False)

    return render_template(
        "admin/aktivitas.html",
        data=data,
        q=q,
        halaman_aktif="aktivitas",
    )
