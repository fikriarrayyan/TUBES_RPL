
from datetime import datetime
from zoneinfo import ZoneInfo

from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from extensions import db

from models import (
    User,
    Mahasiswa,
    Dosen,
    Jadwal,
    PengajuanKonsultasi,
    Notifikasi,
    AktivitasSistem
)


# Status aktif sesuai keputusan Product Owner
STATUS_AKTIF = ("menunggu", "disetujui")


# =====================================================
# KF-05 / UC-04 - PENGAJUAN KONSULTASI AKADEMIK
# =====================================================

def ajukan_konsultasi(
    id_mahasiswa,
    id_jadwal,
    topik,
    keterangan=None
):
    try:
        # 1. Validasi topik konsultasi
        topik = (topik or "").strip()
        keterangan = (keterangan or "").strip()

        if not topik:
            raise ValueError(
                "Topik konsultasi wajib diisi."
            )

        if len(topik) > 200:
            raise ValueError(
                "Topik maksimal 200 karakter."
            )

        # 2. Validasi akun mahasiswa
        mahasiswa = db.session.get(
            Mahasiswa,
            id_mahasiswa
        )

        akun = db.session.get(User, id_mahasiswa)

        if (
            not mahasiswa
            or not akun
            or akun.role != "mahasiswa"
            or akun.status_akun != "aktif"
        ):
            raise ValueError(
                "Akun mahasiswa tidak valid atau tidak aktif."
            )

        # 3. Mengambil dan mengunci jadwal
        jadwal = Jadwal.query.filter_by(
            id_jadwal=id_jadwal
        ).with_for_update().first()

        if not jadwal:
            raise ValueError(
                "Jadwal konsultasi tidak ditemukan."
            )

        # 4. Validasi akun dosen
        profil_dosen = db.session.get(
            Dosen,
            jadwal.id_dosen
        )

        akun_dosen = db.session.get(
            User,
            jadwal.id_dosen
        )

        if (
            not profil_dosen
            or not akun_dosen
            or akun_dosen.role != "dosen"
            or akun_dosen.status_akun != "aktif"
        ):
            raise ValueError(
                "Akun dosen tidak aktif atau tidak valid."
            )

        # 5. Validasi ketersediaan jadwal
        if jadwal.status_jadwal != "tersedia":
            raise ValueError(
                "Jadwal konsultasi tidak tersedia."
            )

        # 6. Validasi waktu konsultasi
        zona_wita = ZoneInfo("Asia/Makassar")

        waktu_jadwal = datetime.combine(
            jadwal.tanggal,
            jadwal.jam_mulai
        ).replace(tzinfo=zona_wita)

        if waktu_jadwal <= datetime.now(zona_wita):
            raise ValueError(
                "Waktu konsultasi sudah berlalu."
            )

        # 7. Pencegahan double booking
        pengajuan_aktif = (
            PengajuanKonsultasi.query.filter_by(
                id_jadwal_aktif=id_jadwal
            ).first()
        )

        if pengajuan_aktif:
            raise ValueError(
                "Jadwal sudah memiliki pengajuan aktif."
            )

        # 8. Membuat pengajuan
        pengajuan = PengajuanKonsultasi(
            id_mahasiswa=id_mahasiswa,
            id_jadwal=id_jadwal,
            topik=topik,
            keterangan=keterangan or None,
            status_pengajuan="menunggu"
        )

        db.session.add(pengajuan)
        db.session.flush()

        id_pengajuan = pengajuan.id_pengajuan

        # 9. Memperbarui status jadwal
        jadwal.status_jadwal = "terisi"

        # 10. Membuat notifikasi dosen
        notifikasi = Notifikasi(
            id_user_penerima=jadwal.id_dosen,
            id_pengajuan=id_pengajuan,
            pesan=(
                f"{akun.nama} mengajukan konsultasi "
                f"akademik dengan topik: {topik}"
            ),
            status_dibaca="belum_dibaca"
        )

        db.session.add(notifikasi)

        # 11. Mencatat aktivitas sistem
        aktivitas = AktivitasSistem(
            id_user=id_mahasiswa,
            aktivitas="Mengajukan konsultasi akademik",
            detail=f"ID pengajuan: {id_pengajuan}"
        )

        db.session.add(aktivitas)

        # 12. Menyimpan transaksi
        db.session.commit()

        return {
            "berhasil": True,
            "pesan": "Pengajuan konsultasi berhasil dikirim.",
            "id_pengajuan": id_pengajuan
        }

    except ValueError as error:
        db.session.rollback()

        return {
            "berhasil": False,
            "pesan": str(error)
        }

    except IntegrityError as error:
        db.session.rollback()

        if "uq_pengajuan_jadwal_aktif" in str(error.orig):
            pesan = (
                "Jadwal sudah diambil oleh mahasiswa lain. "
                "Silakan memilih jadwal lain."
            )
        else:
            pesan = "Data pengajuan tidak dapat disimpan."

        return {
            "berhasil": False,
            "pesan": pesan
        }

    except SQLAlchemyError:
        db.session.rollback()

        return {
            "berhasil": False,
            "pesan": "Terjadi kesalahan pada database."
        }
