from flask import (Blueprint, render_template, request, redirect,
                   url_for, flash, current_app)
from flask_login import login_required, current_user
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db
from models import User, Mahasiswa, Dosen  # SESUAIKAN nama kolom dengan model kamu

account = Blueprint("account", __name__)


def _form(title, fields, submit, links=None):
    return render_template("account_form.html", title=title, fields=fields,
                           submit=submit, links=links or [])


def _serializer():
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"], salt="reset-sandi")


# ---------- REGISTRASI ----------
@account.route("/daftar")
def daftar():
    if current_user.is_authenticated:
        return redirect(url_for("auth.dashboard"))
    return render_template("daftar_pilih.html")


@account.route("/daftar/mahasiswa", methods=["GET", "POST"])
def daftar_mahasiswa():
    if request.method == "POST":
        f = request.form
        nim, email, nama = f["nim"].strip(), f["email"].strip().lower(), f["nama"].strip()
        angkatan = f.get("angkatan", "").strip()
        err = None
        if not (nim and email and nama and angkatan and f["password"]):
            err = "Semua kolom wajib diisi."
        elif not (angkatan.isdigit() and 2000 <= int(angkatan) <= 2100):
            err = "Angkatan harus berupa tahun, misalnya 2025."
        elif len(f["password"]) < 8:
            err = "Kata sandi minimal 8 karakter."
        elif f["password"] != f["konfirmasi"]:
            err = "Konfirmasi kata sandi tidak sama."
        elif User.query.filter_by(email=email).first():
            err = "Email sudah terdaftar."
        elif Mahasiswa.query.filter_by(nim=nim).first():
            err = "NIM sudah terdaftar."
        if err:
            flash(err, "error")
        else:
            u = User(email=email, nama=nama, role="mahasiswa",
                     password_hash=generate_password_hash(f["password"]))
            db.session.add(u)
            db.session.flush()
            db.session.add(Mahasiswa(id_user=u.id_user, nim=nim, angkatan=int(angkatan)))
            db.session.commit()
            flash("Registrasi berhasil. Silakan login.", "success")
            return redirect(url_for("auth.login"))
    v = request.form
    return _form("Daftar sebagai Mahasiswa", [
        dict(name="nim", label="NIM", value=v.get("nim", "")),
        dict(name="nama", label="Nama Lengkap", value=v.get("nama", "")),
        dict(name="email", label="Email", type="email", value=v.get("email", "")),
        dict(name="angkatan", label="Angkatan (tahun, contoh 2025)", value=v.get("angkatan", "")),
        dict(name="password", label="Kata Sandi", type="password"),
        dict(name="konfirmasi", label="Konfirmasi Kata Sandi", type="password"),
    ], "Daftar", [("Sudah punya akun? Login", url_for("auth.login"))])


@account.route("/daftar/dosen", methods=["GET", "POST"])
def daftar_dosen():
    if request.method == "POST":
        f = request.form
        nidn, email, nama = f["nidn"].strip(), f["email"].strip().lower(), f["nama"].strip()
        err = None
        if not (nidn and email and nama and f["password"]):
            err = "Semua kolom wajib diisi."
        elif len(f["password"]) < 8:
            err = "Kata sandi minimal 8 karakter."
        elif f["password"] != f["konfirmasi"]:
            err = "Konfirmasi kata sandi tidak sama."
        elif User.query.filter_by(email=email).first():
            err = "Email sudah terdaftar."
        elif Dosen.query.filter_by(nidn=nidn).first():
            err = "NIDN sudah terdaftar."
        if err:
            flash(err, "error")
        else:
            u = User(email=email, nama=nama, role="dosen",
                     password_hash=generate_password_hash(f["password"]))
            db.session.add(u)
            db.session.flush()
            db.session.add(Dosen(id_user=u.id_user, nidn=nidn,
                             bidang_keahlian=f.get("bidang_keahlian", "").strip() or None))
            db.session.commit()
            flash("Registrasi dosen berhasil. Silakan login.", "success")
            return redirect(url_for("auth.login"))
    v = request.form
    return _form("Daftar sebagai Dosen", [
        dict(name="nidn", label="NIDN", value=v.get("nidn", "")),
        dict(name="nama", label="Nama Lengkap", value=v.get("nama", "")),
        dict(name="email", label="Email", type="email", value=v.get("email", "")),
        dict(name="bidang_keahlian", label="Bidang Keahlian (opsional)",
             value=v.get("bidang_keahlian", ""), optional=True),
        dict(name="password", label="Kata Sandi", type="password"),
        dict(name="konfirmasi", label="Konfirmasi Kata Sandi", type="password"),
    ], "Daftar", [("Sudah punya akun? Login", url_for("auth.login"))])


# ---------- LUPA / RESET SANDI (demo lokal tanpa email) ----------
@account.route("/lupa-sandi", methods=["GET", "POST"])
def lupa_sandi():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        u = User.query.filter_by(email=email).first()
        if u:
            token = _serializer().dumps(u.id_user)
            link = url_for("account.reset_sandi", token=token, _external=True)
            # Tanpa SMTP: link ditampilkan di layar + terminal (khusus demo lokal)
            print("LINK RESET:", link)
            flash("Tautan reset (berlaku 30 menit): " + link, "success")
        else:
            flash("Email tidak ditemukan.", "error")
    return _form("Lupa Kata Sandi",
                 [dict(name="email", label="Email akun", type="email")],
                 "Buat Tautan Reset", [("Kembali ke Login", url_for("auth.login"))])


@account.route("/reset-sandi/<token>", methods=["GET", "POST"])
def reset_sandi(token):
    try:
        uid = _serializer().loads(token, max_age=1800)
    except (BadSignature, SignatureExpired):
        flash("Tautan tidak valid atau kedaluwarsa.", "error")
        return redirect(url_for("account.lupa_sandi"))
    u = db.session.get(User, uid)
    if request.method == "POST":
        p, k = request.form["password"], request.form["konfirmasi"]
        if len(p) < 8:
            flash("Kata sandi minimal 8 karakter.", "error")
        elif p != k:
            flash("Konfirmasi kata sandi tidak sama.", "error")
        else:
            u.password_hash = generate_password_hash(p)
            db.session.commit()
            flash("Kata sandi berhasil direset. Silakan login.", "success")
            return redirect(url_for("auth.login"))
    return _form("Reset Kata Sandi", [
        dict(name="password", label="Kata Sandi Baru", type="password"),
        dict(name="konfirmasi", label="Konfirmasi", type="password")], "Simpan")


# ---------- AKUN SAYA ----------
def _profil():
    if current_user.role == "mahasiswa":
        return Mahasiswa.query.filter_by(id_user=current_user.id_user).first(), "NIM", "nim"
    return Dosen.query.filter_by(id_user=current_user.id_user).first(), "NIDN", "nidn"


@account.route("/akun")
@login_required
def akun():
    p, label, attr = _profil()
    return render_template("akun.html", p=p, id_label=label,
                           id_value=getattr(p, attr, "-") if p else "-")


@account.route("/akun/edit", methods=["GET", "POST"])
@login_required
def edit_profil():
    p, label, attr = _profil()
    if request.method == "POST":
        nama, email = request.form["nama"].strip(), request.form["email"].strip().lower()
        dup = User.query.filter(User.email == email, User.id_user != current_user.id_user).first()
        if not nama or not email:
            flash("Nama dan email wajib diisi.", "error")
        elif dup:
            flash("Email sudah dipakai akun lain.", "error")
        else:
            current_user.nama, current_user.email = nama, email
            if p and current_user.role == "dosen":
                p.bidang_keahlian = request.form.get("bidang_keahlian", "").strip() or None
            elif p:
                ang = request.form.get("angkatan", "").strip()
                if ang.isdigit() and 2000 <= int(ang) <= 2100:
                    p.angkatan = int(ang)
            db.session.commit()
            flash("Profil berhasil diperbarui.", "success")
            return redirect(url_for("account.akun"))
    return _form("Edit Profil", [
        dict(name="id", label=label + " (tidak dapat diubah)",
             value=getattr(p, attr, ""), readonly=True),
        dict(name="nama", label="Nama Lengkap", value=current_user.nama),
        dict(name="email", label="Email", type="email", value=current_user.email),
        (dict(name="bidang_keahlian", label="Bidang Keahlian (opsional)",
              value=getattr(p, "bidang_keahlian", "") or "", optional=True)
         if current_user.role == "dosen" else
         dict(name="angkatan", label="Angkatan", value=getattr(p, "angkatan", "") or "")),
    ], "Simpan", [("Batal", url_for("account.akun"))])


@account.route("/akun/ubah-sandi", methods=["GET", "POST"])
@login_required
def ubah_sandi():
    if request.method == "POST":
        lama, baru, k = (request.form[x] for x in ("lama", "baru", "konfirmasi"))
        if not check_password_hash(current_user.password_hash, lama):
            flash("Kata sandi lama salah.", "error")
        elif len(baru) < 8:
            flash("Kata sandi baru minimal 8 karakter.", "error")
        elif baru != k:
            flash("Konfirmasi kata sandi tidak sama.", "error")
        else:
            current_user.password_hash = generate_password_hash(baru)
            db.session.commit()
            flash("Kata sandi berhasil diubah.", "success")
            return redirect(url_for("account.akun"))
    return _form("Ubah Kata Sandi", [
        dict(name="lama", label="Kata Sandi Lama", type="password"),
        dict(name="baru", label="Kata Sandi Baru", type="password"),
        dict(name="konfirmasi", label="Konfirmasi Kata Sandi Baru", type="password"),
    ], "Simpan", [("Batal", url_for("account.akun"))])
