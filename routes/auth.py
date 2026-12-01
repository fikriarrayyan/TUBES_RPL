from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import check_password_hash
from models import User

auth = Blueprint("auth", __name__)


@auth.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()
        if user and user.is_active and check_password_hash(user.password_hash, password):
            login_user(user)
            return redirect(url_for("auth.dashboard"))
        flash("Email atau kata sandi salah.")
    return render_template("auth/login.html")


@auth.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.login"))


@auth.route("/dashboard")
@login_required
def dashboard():
    if current_user.role == "dosen":
        return render_template("dashboard_dosen.html")
    return render_template("dashboard_mahasiswa.html")
    return f"Halo {current_user.nama}, peran: {current_user.role}. <a href='/logout'>Keluar</a>"
