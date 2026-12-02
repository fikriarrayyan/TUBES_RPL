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
# Status pengajuan yang masih aktif
STATUS_AKTIF = ("menunggu", "disetujui")
# =====================================================
# KF-05 - PENGAJUAN KONSULTASI AKADEMIK
# =====================================================
def ajukan_konsultasi(
    id_mahasiswa,
    id_jadwal,
    topik,
    keterangan=None
):
    try:
        # 1. Validasi topik
        topik = (topik or "").strip()
        keterangan = (keterangan or "").strip()
        if not topik:
            raise ValueError("Topik konsultasi wajib diisi.")
        if len(topik) > 200:
            raise ValueError("Topik maksimal 200 karakter.")
        # 2. Validasi mahasiswa
        mahasiswa = db.session.get(
            Mahasiswa,
            id_mahasiswa
        )
        akun = db.session.get(
            User,
            id_mahasiswa
        )
        if (
            not mahasiswa
            or not akun
            or akun.role != "mahasiswa"
            or akun.status_akun != "aktif"
        ):
            raise ValueError(
                "Akun mahasiswa tidak valid atau tidak aktif."
            )
        # 3. Mengunci jadwal
        jadwal = (
            Jadwal.query
            .filter_by(id_jadwal=id_jadwal)
            .with_for_update()
            .first()
        )
        if not jadwal:
            raise ValueError(
                "Jadwal konsultasi tidak ditemukan."
            )
        # 4. Validasi dosen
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
        # 5. Validasi status jadwal
        if jadwal.status_jadwal != "tersedia":
            raise ValueError(
                "Jadwal konsultasi tidak tersedia."
            )
        # 6. Validasi waktu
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
            PengajuanKonsultasi.query
            .filter_by(id_jadwal_aktif=id_jadwal)
            .first()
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
        id_pengajuan_baru = pengajuan.id_pengajuan
        # 9. Memperbarui jadwal
        jadwal.status_jadwal = "terisi"
        # 10. Notifikasi dosen
        db.session.add(
            Notifikasi(
                id_user_penerima=jadwal.id_dosen,
                id_pengajuan=id_pengajuan_baru,
                pesan=(
                    f"{akun.nama} mengajukan konsultasi "
                    f"akademik dengan topik: {topik}"
                ),
                status_dibaca="belum_dibaca"
            )
        )
        # 11. Mencatat aktivitas
        db.session.add(
            AktivitasSistem(
                id_user=id_mahasiswa,
                aktivitas="Mengajukan konsultasi akademik",
                detail=f"ID pengajuan: {id_pengajuan_baru}"
            )
        )
        # 12. Commit
        db.session.commit()
        return {
            "berhasil": True,
            "pesan": "Pengajuan konsultasi berhasil dikirim.",
            "id_pengajuan": id_pengajuan_baru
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
# =====================================================
# KF - PENOLAKAN PENGAJUAN KONSULTASI OLEH DOSEN
# =====================================================
def tolak_pengajuan_konsultasi(
    id_pengajuan,
    id_dosen
):
    try:
        # 1. Membaca pengajuan untuk mendapatkan ID jadwal
        pengajuan_awal = (
            PengajuanKonsultasi.query
            .filter_by(id_pengajuan=id_pengajuan)
            .first()
        )
        if not pengajuan_awal:
            raise ValueError(
                "Pengajuan konsultasi tidak ditemukan."
            )
        id_jadwal = pengajuan_awal.id_jadwal
        # 2. Mengunci jadwal terlebih dahulu
        jadwal = (
            Jadwal.query
            .filter_by(id_jadwal=id_jadwal)
            .with_for_update()
            .first()
        )
        if not jadwal:
            raise ValueError(
                "Jadwal konsultasi tidak ditemukan."
            )
        # 3. Mengunci dan mengambil ulang pengajuan
        pengajuan = (
            PengajuanKonsultasi.query
            .filter_by(id_pengajuan=id_pengajuan)
            .with_for_update()
            .first()
        )
        if not pengajuan:
            raise ValueError(
                "Pengajuan konsultasi tidak ditemukan."
            )
        # 4. Memastikan pengajuan masih menggunakan jadwal yang sama
        if pengajuan.id_jadwal != jadwal.id_jadwal:
            raise ValueError(
                "Data jadwal pengajuan telah berubah."
            )
        # 5. Hanya menunggu dan disetujui yang boleh ditolak
        if pengajuan.status_pengajuan not in STATUS_AKTIF:
            raise ValueError(
                "Hanya pengajuan berstatus menunggu "
                "atau disetujui yang dapat ditolak."
            )
        # 6. Validasi kepemilikan jadwal
        if jadwal.id_dosen != id_dosen:
            raise ValueError(
                "Anda tidak memiliki hak untuk menolak pengajuan ini."
            )
        # 7. Validasi akun dosen
        akun_dosen = db.session.get(
            User,
            id_dosen
        )
        if (
            not akun_dosen
            or akun_dosen.role != "dosen"
            or akun_dosen.status_akun != "aktif"
        ):
            raise ValueError(
                "Akun dosen tidak valid atau tidak aktif."
            )
        # 8. Mengubah status pengajuan
        pengajuan.status_pengajuan = "ditolak"
        # Memperbarui generated column di database
        db.session.flush()
        # 9. Memeriksa pengajuan aktif lainnya
        pengajuan_aktif = (
            PengajuanKonsultasi.query
            .filter_by(id_jadwal_aktif=id_jadwal)
            .first()
        )
        # 10. Mengembalikan jadwal jika tidak ada pengajuan aktif
        if (
            not pengajuan_aktif
            and jadwal.status_jadwal == "terisi"
        ):
            jadwal.status_jadwal = "tersedia"
        # Jadwal nonaktif tidak diubah.
        # 11. Membuat notifikasi mahasiswa
        db.session.add(
            Notifikasi(
                id_user_penerima=pengajuan.id_mahasiswa,
                id_pengajuan=pengajuan.id_pengajuan,
                pesan=(
                    "Pengajuan konsultasi akademik Anda "
                    "ditolak oleh dosen."
                ),
                status_dibaca="belum_dibaca"
            )
        )
        # 12. Mencatat aktivitas dosen
        db.session.add(
            AktivitasSistem(
                id_user=id_dosen,
                aktivitas="Menolak pengajuan konsultasi",
                detail=f"ID pengajuan: {id_pengajuan}"
            )
        )
        # 13. Menyimpan seluruh transaksi
        db.session.commit()
        return {
            "berhasil": True,
            "pesan": "Pengajuan konsultasi berhasil ditolak."
        }
    except ValueError as error:
        db.session.rollback()
        return {
            "berhasil": False,
            "pesan": str(error)
        }
    except IntegrityError:
        db.session.rollback()
        return {
            "berhasil": False,
            "pesan": "Data penolakan tidak dapat disimpan."
        }
    except SQLAlchemyError:
        db.session.rollback()
        return {
            "berhasil": False,
            "pesan": "Terjadi kesalahan pada database."
        }
# =====================================================
# HALAMAN DAFTAR PENGAJUAN UNTUK DOSEN
# =====================================================


# =====================================================
# PERSETUJUAN PENGAJUAN OLEH DOSEN
# =====================================================
def setujui_pengajuan_konsultasi(id_pengajuan, id_dosen):
    try:
        pengajuan = (
            PengajuanKonsultasi.query
            .join(Jadwal, PengajuanKonsultasi.id_jadwal == Jadwal.id_jadwal)
            .filter(PengajuanKonsultasi.id_pengajuan == id_pengajuan)
            .with_for_update()
            .first()
        )
        if not pengajuan:
            raise ValueError("Pengajuan konsultasi tidak ditemukan.")
        jadwal = db.session.get(Jadwal, pengajuan.id_jadwal)
        akun_dosen = db.session.get(User, id_dosen)
        if not jadwal or jadwal.id_dosen != id_dosen:
            raise ValueError("Anda tidak memiliki hak untuk menyetujui pengajuan ini.")
        if not akun_dosen or akun_dosen.role != "dosen" or akun_dosen.status_akun != "aktif":
            raise ValueError("Akun dosen tidak valid atau tidak aktif.")
        if pengajuan.status_pengajuan != "menunggu":
            raise ValueError("Hanya pengajuan berstatus menunggu yang dapat disetujui.")

        pengajuan.status_pengajuan = "disetujui"
        db.session.add(Notifikasi(
            id_user_penerima=pengajuan.id_mahasiswa,
            id_pengajuan=pengajuan.id_pengajuan,
            pesan=f"Pengajuan konsultasi Anda untuk topik '{pengajuan.topik}' telah disetujui.",
            status_dibaca="belum_dibaca",
        ))
        db.session.add(AktivitasSistem(
            id_user=id_dosen,
            aktivitas="Menyetujui pengajuan konsultasi",
            detail=f"ID pengajuan: {id_pengajuan}",
        ))
        db.session.commit()
        return {"berhasil": True, "pesan": "Pengajuan konsultasi berhasil disetujui."}
    except ValueError as error:
        db.session.rollback()
        return {"berhasil": False, "pesan": str(error)}
    except SQLAlchemyError:
        db.session.rollback()
        return {"berhasil": False, "pesan": "Terjadi kesalahan pada database saat menyetujui pengajuan."}


# =====================================================
# PENAWARAN JADWAL ALTERNATIF OLEH DOSEN
# =====================================================
def tawarkan_jadwal_alternatif(id_pengajuan, id_dosen, jadwal_alternatif, catatan=None):
    try:
        pengajuan = PengajuanKonsultasi.query.filter_by(
            id_pengajuan=id_pengajuan
        ).with_for_update().first()
        if not pengajuan:
            raise ValueError("Pengajuan konsultasi tidak ditemukan.")

        jadwal = db.session.get(Jadwal, pengajuan.id_jadwal)
        akun_dosen = db.session.get(User, id_dosen)
        if not jadwal or jadwal.id_dosen != id_dosen:
            raise ValueError("Anda tidak memiliki hak untuk mengubah pengajuan ini.")
        if not akun_dosen or akun_dosen.role != "dosen" or akun_dosen.status_akun != "aktif":
            raise ValueError("Akun dosen tidak valid atau tidak aktif.")
        if pengajuan.status_pengajuan != "menunggu":
            raise ValueError("Jadwal alternatif hanya dapat diberikan pada pengajuan yang masih menunggu.")
        if not isinstance(jadwal_alternatif, datetime):
            raise ValueError("Tanggal dan waktu alternatif tidak valid.")
        zona_wita = ZoneInfo("Asia/Makassar")
        if jadwal_alternatif <= datetime.now(zona_wita).replace(tzinfo=None):
            raise ValueError("Jadwal alternatif harus berada pada waktu mendatang.")

        pengajuan.status_pengajuan = "alternatif"
        pengajuan.jadwal_alternatif = jadwal_alternatif
        pengajuan.catatan_dosen = (catatan or "").strip() or None
        # Slot awal dilepas karena dosen menawarkan waktu pengganti.
        if jadwal.status_jadwal == "terisi":
            jadwal.status_jadwal = "tersedia"

        db.session.add(Notifikasi(
            id_user_penerima=pengajuan.id_mahasiswa,
            id_pengajuan=pengajuan.id_pengajuan,
            pesan=f"Dosen menawarkan jadwal alternatif untuk konsultasi '{pengajuan.topik}'. Silakan periksa status pengajuan.",
            status_dibaca="belum_dibaca",
        ))
        db.session.add(AktivitasSistem(
            id_user=id_dosen,
            aktivitas="Menawarkan jadwal alternatif konsultasi",
            detail=f"ID pengajuan: {id_pengajuan}; alternatif: {jadwal_alternatif}",
        ))
        db.session.commit()
        return {"berhasil": True, "pesan": "Jadwal alternatif berhasil dikirim kepada mahasiswa."}
    except ValueError as error:
        db.session.rollback()
        return {"berhasil": False, "pesan": str(error)}
    except SQLAlchemyError:
        db.session.rollback()
        return {"berhasil": False, "pesan": "Terjadi kesalahan pada database saat menyimpan jadwal alternatif."}


# =====================================================
# PENYELESAIAN KONSULTASI DAN PENCATATAN RIWAYAT
# =====================================================
def selesaikan_konsultasi(id_pengajuan, id_dosen, catatan=None):
    from models import RiwayatKonsultasi
    try:
        pengajuan = PengajuanKonsultasi.query.filter_by(
            id_pengajuan=id_pengajuan
        ).with_for_update().first()
        if not pengajuan:
            raise ValueError("Pengajuan konsultasi tidak ditemukan.")
        jadwal = db.session.get(Jadwal, pengajuan.id_jadwal)
        if not jadwal or jadwal.id_dosen != id_dosen:
            raise ValueError("Anda tidak memiliki hak untuk menyelesaikan konsultasi ini.")
        if pengajuan.status_pengajuan != "disetujui":
            raise ValueError("Hanya konsultasi yang telah disetujui yang dapat diselesaikan.")

        waktu_mulai = datetime.combine(jadwal.tanggal, jadwal.jam_mulai)
        zona_wita = ZoneInfo("Asia/Makassar")
        if waktu_mulai > datetime.now(zona_wita).replace(tzinfo=None):
            raise ValueError("Konsultasi belum dapat diselesaikan karena jadwalnya belum berlangsung.")

        pengajuan.status_pengajuan = "selesai"
        catatan_final = (catatan or "").strip() or pengajuan.catatan_dosen
        pengajuan.catatan_dosen = catatan_final
        riwayat = RiwayatKonsultasi.query.filter_by(id_pengajuan=id_pengajuan).first()
        if not riwayat:
            db.session.add(RiwayatKonsultasi(
                id_pengajuan=id_pengajuan,
                tanggal_konsultasi=waktu_mulai,
                topik=pengajuan.topik,
                catatan=catatan_final,
            ))
        else:
            riwayat.tanggal_konsultasi = waktu_mulai
            riwayat.topik = pengajuan.topik
            riwayat.catatan = catatan_final

        db.session.add(Notifikasi(
            id_user_penerima=pengajuan.id_mahasiswa,
            id_pengajuan=pengajuan.id_pengajuan,
            pesan=f"Konsultasi dengan topik '{pengajuan.topik}' telah ditandai selesai.",
            status_dibaca="belum_dibaca",
        ))
        db.session.add(AktivitasSistem(
            id_user=id_dosen,
            aktivitas="Menyelesaikan konsultasi",
            detail=f"ID pengajuan: {id_pengajuan}",
        ))
        db.session.commit()
        return {"berhasil": True, "pesan": "Konsultasi selesai dan berhasil dicatat dalam riwayat."}
    except ValueError as error:
        db.session.rollback()
        return {"berhasil": False, "pesan": str(error)}
    except SQLAlchemyError:
        db.session.rollback()
        return {"berhasil": False, "pesan": "Terjadi kesalahan pada database saat menyelesaikan konsultasi."}
