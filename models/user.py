from flask_login import UserMixin
from extensions import db, login_manager


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id_user = db.Column(db.BigInteger, primary_key=True)
    nama = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum("mahasiswa", "dosen", "admin"), nullable=False)
    status_akun = db.Column(db.Enum("aktif", "nonaktif"), default="aktif")

    def get_id(self):
        return str(self.id_user)

    @property
    def is_active(self):
        return self.status_akun == "aktif"


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))