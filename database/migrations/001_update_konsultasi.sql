
USE `konsulin_db`;

-- KonsulIn - Migrasi 001
-- Pencegahan double booking konsultasi akademik.
-- Status aktif: menunggu dan disetujui.

ALTER TABLE `pengajuan_konsultasi`
ADD COLUMN IF NOT EXISTS `id_jadwal_aktif`
BIGINT UNSIGNED GENERATED ALWAYS AS (
    CASE
        WHEN `status_pengajuan` IN (
            'menunggu',
            'disetujui'
        )
        THEN `id_jadwal`
        ELSE NULL
    END
) STORED,
ADD UNIQUE INDEX IF NOT EXISTS
`uq_pengajuan_jadwal_aktif` (`id_jadwal_aktif`);
