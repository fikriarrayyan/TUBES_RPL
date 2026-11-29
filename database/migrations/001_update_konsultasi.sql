
-- =====================================================
-- KonsulIn - Migrasi Database 001
-- Developer 3 - Modul Konsultasi Akademik
-- =====================================================

-- Hanya untuk database dengan struktur awal.
-- Backup database sebelum menjalankan migrasi.

USE `konsulin`;

-- =====================================================
-- 1. Relasi Mahasiswa dengan Dosen PA
-- =====================================================

ALTER TABLE `mahasiswa`
ADD COLUMN `id_dosen_pa` BIGINT UNSIGNED NULL
AFTER `angkatan`,
ADD CONSTRAINT `fk_mahasiswa_dosen_pa`
FOREIGN KEY (`id_dosen_pa`)
REFERENCES `dosen` (`id_user`)
ON UPDATE CASCADE
ON DELETE RESTRICT;


-- =====================================================
-- 2. Pencegahan Double Booking
-- =====================================================

ALTER TABLE `pengajuan_konsultasi`
ADD COLUMN `id_jadwal_aktif` BIGINT UNSIGNED
GENERATED ALWAYS AS (
    CASE
        WHEN `status_pengajuan` IN (
            'menunggu',
            'diterima',
            'menunggu_konfirmasi_alternatif'
        )
        THEN `id_jadwal`
        ELSE NULL
    END
) STORED,
ADD UNIQUE KEY `uq_pengajuan_jadwal_aktif`
(`id_jadwal_aktif`);
