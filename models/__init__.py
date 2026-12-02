from flask_login import UserMixin
from datetime import datetime
from werkzeug.security import check_password_hash, generate_password_hash

from extensions import db
from sqlalchemy.dialects.mysql import BIGINT, YEAR
from sqlalchemy import CheckConstraint, UniqueConstraint, Computed


# =====================================================
# 1. TABEL USERS
# =====================================================

class User(db.Model, UserMixin):
    def get_id(self):
        return str(self.id_user)
    __tablename__ = "users"

    id_user = db.Column(
        BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True
    )

    nama = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    role = db.Column(
        db.Enum("mahasiswa", "dosen", "admin"),
        nullable=False
    )

    status_akun = db.Column(
        db.Enum("aktif", "nonaktif"),
        nullable=False,
        server_default="aktif"
    )

    dibuat_pada = db.Column(
        db.TIMESTAMP,
        nullable=False,
        server_default=db.func.current_timestamp()
    )

    diperbarui_pada = db.Column(
        db.TIMESTAMP,
        nullable=False,
        server_default=db.func.current_timestamp(),
        onupdate=db.func.current_timestamp()
    )

    mahasiswa = db.relationship(
        "Mahasiswa",
        back_populates="user",
        uselist=False,
        passive_deletes=True
    )
    dosen = db.relationship(
        "Dosen",
        back_populates="user",
        uselist=False,
        passive_deletes=True
    )
    admin = db.relationship(
        "Admin",
        back_populates="user",
        uselist=False,
        passive_deletes=True
    )
    aktivitas = db.relationship(
        "AktivitasSistem",
        back_populates="user",
        lazy="dynamic",
        passive_deletes=True
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def is_active(self):
        return self.status_akun == "aktif"



# =====================================================
# 2. TABEL MAHASISWA
# =====================================================

class Mahasiswa(db.Model):
    __tablename__ = "mahasiswa"

    id_user = db.Column(
        BIGINT(unsigned=True),
        db.ForeignKey(
            "users.id_user",
            ondelete="CASCADE",
            onupdate="CASCADE"
        ),
        primary_key=True
    )

    nim = db.Column(
        db.String(30),
        unique=True,
        nullable=False
    )

    angkatan = db.Column(
        YEAR,
        nullable=False
    )

    user = db.relationship("User", back_populates="mahasiswa")

# =====================================================
# 3. TABEL DOSEN
# =====================================================

class Dosen(db.Model):
    __tablename__ = "dosen"

    id_user = db.Column(
        BIGINT(unsigned=True),
        db.ForeignKey(
            "users.id_user",
            ondelete="CASCADE",
            onupdate="CASCADE"
        ),
        primary_key=True
    )

    nidn = db.Column(
        db.String(30),
        unique=True,
        nullable=False
    )

    bidang_keahlian = db.Column(
        db.String(150),
        nullable=True
    )

    user = db.relationship("User", back_populates="dosen")
    daftar_jadwal = db.relationship(
        "Jadwal",
        back_populates="dosen",
        order_by="Jadwal.tanggal.desc(), Jadwal.jam_mulai.asc()",
        passive_deletes=True
    )


# =====================================================
# 4. TABEL ADMIN
# =====================================================

class Admin(db.Model):
    __tablename__ = "admin"

    id_user = db.Column(
        BIGINT(unsigned=True),
        db.ForeignKey(
            "users.id_user",
            ondelete="CASCADE",
            onupdate="CASCADE"
        ),
        primary_key=True
    )

    user = db.relationship("User", back_populates="admin")


# =====================================================
# 5. TABEL JADWAL
# =====================================================

class Jadwal(db.Model):
    __tablename__ = "jadwal"

    id_jadwal = db.Column(
        BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True
    )

    id_dosen = db.Column(
        BIGINT(unsigned=True),
        db.ForeignKey(
            "dosen.id_user",
            onupdate="CASCADE"
        ),
        nullable=False
    )

    tanggal = db.Column(
        db.Date,
        nullable=False
    )

    jam_mulai = db.Column(
        db.Time,
        nullable=False
    )

    jam_selesai = db.Column(
        db.Time,
        nullable=False
    )

    lokasi = db.Column(
        db.String(150),
        nullable=False
    )

    status_jadwal = db.Column(
        db.Enum("tersedia", "terisi", "nonaktif"),
        nullable=False,
        server_default="tersedia"
    )

    dibuat_pada = db.Column(
        db.TIMESTAMP,
        nullable=False,
        server_default=db.func.current_timestamp()
    )

    __table_args__ = (
        CheckConstraint(
            "jam_selesai > jam_mulai",
            name="chk_jam_jadwal"
        ),
    )

    dosen = db.relationship("Dosen", back_populates="daftar_jadwal")

    @property
    def jam_format(self):
        """Format jam ringkas, contoh: 09:00 – 10:30."""
        mulai = self.jam_mulai.strftime("%H:%M") if hasattr(self.jam_mulai, "strftime") else str(self.jam_mulai)[:5]
        selesai = self.jam_selesai.strftime("%H:%M") if hasattr(self.jam_selesai, "strftime") else str(self.jam_selesai)[:5]
        return f"{mulai} – {selesai}"

    @property
    def tanggal_format(self):
        """Format tanggal bahasa Indonesia."""
        if not self.tanggal:
            return ""
        bulan_nama = [
            "", "Januari", "Februari", "Maret", "April", "Mei", "Juni",
            "Juli", "Agustus", "September", "Oktober", "November", "Desember"
        ]
        hari_nama = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
        hari = hari_nama[self.tanggal.weekday()]
        return f"{hari}, {self.tanggal.day} {bulan_nama[self.tanggal.month]} {self.tanggal.year}"



# =====================================================
# 6. TABEL PENGAJUAN KONSULTASI
# =====================================================

class PengajuanKonsultasi(db.Model):
    __tablename__ = "pengajuan_konsultasi"

    id_pengajuan = db.Column(
        BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True
    )

    id_mahasiswa = db.Column(
        BIGINT(unsigned=True),
        db.ForeignKey(
            "mahasiswa.id_user",
            onupdate="CASCADE"
        ),
        nullable=False
    )

    id_jadwal = db.Column(
        BIGINT(unsigned=True),
        db.ForeignKey(
            "jadwal.id_jadwal",
            onupdate="CASCADE"
        ),
        nullable=False
    )

    topik = db.Column(
        db.String(200),
        nullable=False
    )

    keterangan = db.Column(
        db.Text,
        nullable=True
    )

    tanggal_pengajuan = db.Column(
        db.DateTime,
        nullable=False,
        server_default=db.func.current_timestamp()
    )

    status_pengajuan = db.Column(
        db.Enum(
            "menunggu",
            "disetujui",
            "ditolak",
            "alternatif",
            "selesai"
        ),
        nullable=False,
        server_default="menunggu"
    )

    jadwal_alternatif = db.Column(
        db.DateTime,
        nullable=True
    )

    catatan_dosen = db.Column(
        db.Text,
        nullable=True
    )

    diperbarui_pada = db.Column(
        db.TIMESTAMP,
        nullable=False,
        server_default=db.func.current_timestamp(),
        onupdate=db.func.current_timestamp()
    )

    # Generated column untuk pengajuan aktif
    id_jadwal_aktif = db.Column(
        BIGINT(unsigned=True),
        Computed(
            """
            CASE
                WHEN status_pengajuan IN ('menunggu', 'disetujui')
                THEN id_jadwal
                ELSE NULL
            END
            """,
            persisted=True
        ),
        nullable=True
    )

    # Satu jadwal hanya memiliki satu pengajuan aktif
    __table_args__ = (
    UniqueConstraint(
        "id_jadwal_aktif",
        name="uq_pengajuan_jadwal_aktif"
    ),
)

# =====================================================
# 7. TABEL RIWAYAT KONSULTASI
# =====================================================

class RiwayatKonsultasi(db.Model):
    __tablename__ = "riwayat_konsultasi"

    id_riwayat = db.Column(
        BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True
    )

    id_pengajuan = db.Column(
        BIGINT(unsigned=True),
        db.ForeignKey(
            "pengajuan_konsultasi.id_pengajuan",
            onupdate="CASCADE"
        ),
        unique=True,
        nullable=False
    )

    tanggal_konsultasi = db.Column(
        db.DateTime,
        nullable=False
    )

    topik = db.Column(
        db.String(200),
        nullable=False
    )

    catatan = db.Column(
        db.Text,
        nullable=True
    )

    dibuat_pada = db.Column(
        db.TIMESTAMP,
        nullable=False,
        server_default=db.func.current_timestamp()
    )


# =====================================================
# 8. TABEL NOTIFIKASI
# =====================================================

class Notifikasi(db.Model):
    __tablename__ = "notifikasi"

    id_notifikasi = db.Column(
        BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True
    )

    id_user_penerima = db.Column(
        BIGINT(unsigned=True),
        db.ForeignKey(
            "users.id_user",
            ondelete="CASCADE",
            onupdate="CASCADE"
        ),
        nullable=False
    )

    id_pengajuan = db.Column(
        BIGINT(unsigned=True),
        db.ForeignKey(
            "pengajuan_konsultasi.id_pengajuan",
            ondelete="SET NULL",
            onupdate="CASCADE"
        ),
        nullable=True
    )

    pesan = db.Column(
        db.Text,
        nullable=False
    )

    waktu_kirim = db.Column(
        db.DateTime,
        nullable=False,
        server_default=db.func.current_timestamp()
    )

    status_dibaca = db.Column(
        db.Enum("belum_dibaca", "sudah_dibaca"),
        nullable=False,
        server_default="belum_dibaca"
    )


# =====================================================
# 9. TABEL AKTIVITAS SISTEM
# =====================================================

class AktivitasSistem(db.Model):
    __tablename__ = "aktivitas_sistem"

    id_aktivitas = db.Column(
        BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True
    )

    id_user = db.Column(
        BIGINT(unsigned=True),
        db.ForeignKey(
            "users.id_user",
            ondelete="SET NULL",
            onupdate="CASCADE"
        ),
        nullable=True
    )

    aktivitas = db.Column(
        db.String(200),
        nullable=False
    )

    detail = db.Column(
        db.Text,
        nullable=True
    )

    waktu_aktivitas = db.Column(
        db.DateTime,
        nullable=False,
        server_default=db.func.current_timestamp()
    )

    user = db.relationship("User", back_populates="aktivitas")
