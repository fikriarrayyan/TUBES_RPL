
from datetime import datetime

from extensions import db
from sqlalchemy.dialects.mysql import BIGINT, YEAR
from sqlalchemy import CheckConstraint, UniqueConstraint, Computed


# =====================================================
# 1. TABEL USERS
# =====================================================

class User(db.Model):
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

    id_dosen_pa = db.Column(
        BIGINT(unsigned=True),
        db.ForeignKey(
            "dosen.id_user",
            name="fk_mahasiswa_dosen_pa",
            onupdate="CASCADE",
            ondelete="RESTRICT"
        ),
        nullable=True
    )

    dosen_pa = db.relationship(
        "Dosen",
        foreign_keys=[id_dosen_pa],
        backref="mahasiswa_bimbingan"
    )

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

    nip = db.Column(
        db.String(30),
        unique=True,
        nullable=False
    )

    bidang_keahlian = db.Column(
        db.String(150),
        nullable=True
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
            "diterima",
            "ditolak",
            "menunggu_konfirmasi_alternatif",
            "selesai",
            "dibatalkan"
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
                WHEN status_pengajuan IN (
                    'menunggu',
                    'diterima',
                    'menunggu_konfirmasi_alternatif'
                )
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
