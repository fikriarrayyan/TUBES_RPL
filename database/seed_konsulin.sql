-- ============================================================================
-- KonsulIn — Seed Data Awal (Akun Demo + 17 Dosen + 88 Slot Jadwal)
-- Disesuaikan dengan skema konsulin_db pada database/database_konsulin.sql.
-- Kompatibel dengan MySQL 8.x & MariaDB 10.4+ (Laragon / XAMPP).
--
-- Cara pakai:
--   1. Jalankan database/database_konsulin.sql terlebih dahulu untuk membuat
--      database `konsulin_db` dan struktur 9 tabel.
--   2. Jalankan file ini (database/seed_konsulin.sql) untuk mengisi data awal.
--
-- Akun demo bawaan:
--   - Admin     : admin@konsulin.com     / admin123
--   - Dosen     : dosen@konsulin.com     / dosen123
--   - Mahasiswa : mahasiswa@konsulin.com / mahasiswa123
--   - 16 Dosen lainnya (*@uho.ac.id)     / dosen123
-- ============================================================================

SET NAMES utf8mb4;
SET TIME_ZONE = '+00:00';

USE `konsulin_db`;

START TRANSACTION;

-- 1. Data tabel `users`
INSERT IGNORE INTO `users` (`id_user`, `nama`, `email`, `password_hash`, `role`, `status_akun`, `dibuat_pada`, `diperbarui_pada`) VALUES (1,'Administrator KonsulIn','admin@konsulin.com','scrypt:32768:8:1$l7tgxjeL9YQAj9eb$0b7c0ff6f4dca41f08f2d9c90ff6e496b4e9ff1601e0278906041692d95d574489686b13a67e5c22f53592a137725f3f91b11e31835b530a15b338e5f41889ff','admin','aktif','2026-11-29 15:59:52','2026-11-29 15:59:52'),
(2,'Dr. Ilham Julian Efendi, S.T., M.T.','dosen@konsulin.com','scrypt:32768:8:1$ngWOg0lbNQkDbOYR$85c860fcfea4d1a913ff881e6374eb1519527b856f6c60dfce49ae94647452443594badfa8418180063fecb35f0eb7a116d80bf93e3ae37583a12a2d6eb52555','dosen','aktif','2026-11-29 15:59:52','2026-11-29 15:59:52'),
(3,'Muh Fikri Ar Rayyan','mahasiswa@konsulin.com','scrypt:32768:8:1$ZzgRj7R9Gf6PCELa$abb40152ff96cad55e5b38bf3a11d7860725877b7fe53d22058056324f758b85f0cc501892453f9751f5e536aac0ca42c4c30f4c054b1732ae09a39e556c2d7a','mahasiswa','aktif','2026-11-29 15:59:52','2026-11-29 15:59:52'),
(5,'Muhammad Riansyah Tohamba','muhammad.riansyah@uho.ac.id','scrypt:32768:8:1$MhUuwkShVYR4tE6b$eb2525fe4365f95d83b66cf8cd226f3baeb7da9292087eeb38590575f9b68be06b6cfb5e9c9a66c2ac8eb9be54172730ff14cc21a0f038489034d22884709062','dosen','aktif','2026-11-29 16:32:25','2026-11-29 16:32:25'),
(6,'Budi Wijaya Rauf','budi.wijaya@uho.ac.id','scrypt:32768:8:1$5elXyxxyAqXI1zkY$9029887b07cb873bbcd97bad90cb5ff396bfb47d114392c8389d178b2ad69b3b5d0ec7c997504043c2b403bb7ee7c611987142554def24b6a860a98ca9b771e2','dosen','aktif','2026-11-29 16:32:25','2026-11-29 16:32:25'),
(7,'La Surimi','la.surimi@uho.ac.id','scrypt:32768:8:1$t3z1MK8I95R15Mtd$f72712150260acaafacfc28e00d99a9b1b937795d024c4bf85bc8693e49dce3efcff067c271d4ce80af8338374b42f83935247a58e47a9ecbde252d01367b11a','dosen','aktif','2026-11-29 16:32:25','2026-11-29 16:32:25'),
(8,'Ir. Subardin','subardin@uho.ac.id','scrypt:32768:8:1$Mfl4vGjXdcFozcgG$ef1cceef61575ce7345c1eb35a38ccb59f86d5664a26a87cf70a0eaa07ba98682f52bcc7b9dba7adf22e340acf3bd3a822d6f08451227ae868099f40fbf86c32','dosen','aktif','2026-11-29 16:32:25','2026-11-29 16:32:25'),
(9,'Gusti Arviana Rahman','gusti.arviana@uho.ac.id','scrypt:32768:8:1$n1HRWqYwyORqBzwh$4ee6ab342c5cc0c87e9136c59de0166de7e679dd7f7440dc9b9d13f1d9b311c188b350307787fdc8b88835f59d9bafd483be0df824bdd475ac02dc091b740989','dosen','aktif','2026-11-29 16:32:25','2026-11-29 16:32:25'),
(10,'Bambang Pramono','bambang.pramono@uho.ac.id','scrypt:32768:8:1$GrYXNRm3YjQZ0Vbt$16689bb295b1a4fba5b52b8569bbbd5845de4d7b6f83416aab1840e85f22eb1cb13eb5c5c9d7efc1adbe784616da352179f402229739ca9773cf601f6b376c4a','dosen','aktif','2026-11-29 16:32:25','2026-11-29 16:32:25'),
(11,'Gunawan','gunawan@uho.ac.id','scrypt:32768:8:1$3Rd8GNJ64mXunb5h$8488c33adb9ce448cd2fd36ed07e91ea435264cdde495efbfb4009682e6b6ce9df433b129df5827ccb7b2d5730df12b99e84a91690c8835f26dbf051d9e55e3d','dosen','aktif','2026-11-29 16:32:26','2026-11-29 16:32:26'),
(12,'Ferdinand Murni Hamundu','ferdinand.murni@uho.ac.id','scrypt:32768:8:1$Y3J57kBCZ0yMtAaK$13d40e2907ec8ac035b372ada83a73b461563ec6af5efdd67ce916ee54d090f43199f682348a51203cbcb69b6eecd4a19409c989915dd48dd59544bd3f628aab','dosen','aktif','2026-11-29 16:32:26','2026-11-29 16:32:26'),
(13,'Dr. Andi Tenriawaru','andi.tenriawaru@uho.ac.id','scrypt:32768:8:1$0cnilTO2BK1Jptu5$39ba195dbf802b20817d9cdc718ee65786d500de8315c1f6e45c3ce994738af4e6301ce99713a46a2a2def7751f1c713c6291c2679c642b428efc61cf2c1508e','dosen','aktif','2026-11-29 16:32:26','2026-11-29 16:32:26'),
(14,'Rifa\'atus Shalihah','rifa.atus@uho.ac.id','scrypt:32768:8:1$Z88XhpRBZMvW5W3L$6ad6317ce6066f2fa066980b8f35c8efba95af0fadeabd723273b095b6b03ed8af2d4d9fba297f43ec0565ed6a7007b5f50b42fd09f1880c1c6fff5be6ab69ab','dosen','aktif','2026-11-29 16:32:26','2026-11-29 16:32:26'),
(15,'Dr. Lisnawati Rusmin','lisnawati.rusmin@uho.ac.id','scrypt:32768:8:1$YoJdDgrF67ZpfJln$a2ac96aba9099058dc4e07037346d1d1e493fb3f77ab3787e2e1c2028c732314d6530bc5325224763f265bcf43301041ec691792cadb20177da886ee6b67b3d6','dosen','aktif','2026-11-29 16:32:26','2026-11-29 16:32:26'),
(16,'Arga Wiradarma','arga.wiradarma@uho.ac.id','scrypt:32768:8:1$nce0ZQeONJ6f6HpI$cc028f3292ce21aca39e277a9460fc46f2bceb2403dee7706c97383c34737266e0bd360d0fa2f9cc27000853f15b1f0970759d527b5e049c803dd93381c7200e','dosen','aktif','2026-11-29 16:32:26','2026-11-29 16:32:26'),
(17,'Muhammad Arfan','muhammad.arfan@uho.ac.id','scrypt:32768:8:1$wOzxQpjzYTi5AV6q$3d7d6f8eed67024d881d591247b3be85fe980669cdc56e4bee25ad2f27b837605f988c2de0e41f509e71352c80771c9303618bcf9a9d993da051469bffca7674','dosen','aktif','2026-11-29 16:32:26','2026-11-29 16:32:26'),
(18,'Harmin','harmin@uho.ac.id','scrypt:32768:8:1$WF6H4tJusgRUT9OP$5a22766978872fcb72fb83583853b43369462ea877734287bfed5f01390924a275d6ec092d2a304548506e9b5bafb48465ed9448ed5be159b63ed0e2529d97a5','dosen','aktif','2026-11-29 16:32:26','2026-11-29 16:32:26'),
(19,'Drs. Laode Saidi','laode.saidi@uho.ac.id','scrypt:32768:8:1$atrcE9RFHR85SbmJ$d2bd2e9dbe3935eb429473e5a1864b1baa3a6ee2109ea3d09893dd944be29e37b5798fd033a323983e52a9a42788c7e23896456e62c50f026ebce0169717417f','dosen','aktif','2026-11-29 16:32:26','2026-11-29 16:32:26'),
(20,'Ali Mustopa','ali.mustopa@uho.ac.id','scrypt:32768:8:1$EjuQxx4RbUrBpHuE$7777511c43bcbd2fa95612f5c9d7d08af47512c6ff805e9dc8057f7d2334acfb1698bba4f98bee2e46a36b880db4e6c499dc83f65db55e4b7a1c73eda7fec148','dosen','aktif','2026-11-29 16:32:26','2026-11-29 16:32:26');

-- 2. Data tabel `admin`
INSERT IGNORE INTO `admin` (`id_user`) VALUES (1);

-- 3. Data tabel `dosen` (kolom nidn disesuaikan dengan skema konsulin_db)
INSERT IGNORE INTO `dosen` (`id_user`, `nidn`, `bidang_keahlian`) VALUES (2,'198507152010121001','Rekayasa Perangkat Lunak'),
(5,'DUMMY-NIP-002','Pengolahan Citra Digital'),
(6,'DUMMY-NIP-013','Pengolahan Citra Digital'),
(7,'DUMMY-NIP-005','Jaringan Komputer Lanjut'),
(8,'DUMMY-NIP-004','Big Data'),
(9,'DUMMY-NIP-016','Big Data'),
(10,'DUMMY-NIP-017','Pemrograman Seluler'),
(11,'DUMMY-NIP-001','Internet of Things'),
(12,'DUMMY-NIP-006','Manajemen Proyek Teknologi Informasi'),
(13,'DUMMY-NIP-014','Sistem Pakar'),
(14,'DUMMY-NIP-003','Ilmu Komputer & Informatika'),
(15,'DUMMY-NIP-007','Ilmu Komputer & Informatika'),
(16,'DUMMY-NIP-008','Ilmu Komputer & Informatika'),
(17,'DUMMY-NIP-009','Ilmu Komputer & Informatika'),
(18,'DUMMY-NIP-010','Ilmu Komputer & Informatika'),
(19,'DUMMY-NIP-011','Ilmu Komputer & Informatika'),
(20,'DUMMY-NIP-012','Ilmu Komputer & Informatika');

-- 4. Data tabel `mahasiswa`
INSERT IGNORE INTO `mahasiswa` (`id_user`, `nim`, `angkatan`) VALUES (3,'F1G121001',2023);

-- 5. Data tabel `jadwal` (88 slot jadwal dosen)
INSERT IGNORE INTO `jadwal` (`id_jadwal`, `id_dosen`, `tanggal`, `jam_mulai`, `jam_selesai`, `lokasi`, `status_jadwal`, `dibuat_pada`) VALUES
(1,5,'2026-11-06','10:00:00','12:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','2026-11-29 16:32:25'),
(2,6,'2026-11-06','10:00:00','12:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','2026-11-29 16:32:25'),
(3,5,'2026-11-26','15:00:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','2026-11-29 16:32:25'),
(4,2,'2026-11-03','07:30:00','10:00:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','2026-11-29 16:32:25'),
(5,6,'2026-11-16','10:00:00','12:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','2026-11-29 16:32:25'),
(6,7,'2026-11-17','15:30:00','17:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','2026-11-29 16:32:25'),
(7,8,'2026-11-13','19:00:00','21:30:00','Online via Zoom','tersedia','2026-11-29 16:32:25'),
(8,9,'2026-11-13','19:00:00','21:30:00','Online via Zoom','tersedia','2026-11-29 16:32:25'),
(9,2,'2026-11-04','07:30:00','10:00:00','Fakultas Teknik - Lab. Software Engineer','tersedia','2026-11-29 16:32:25'),
(10,10,'2026-11-04','07:30:00','10:00:00','Fakultas Teknik - Lab. Software Engineer','tersedia','2026-11-29 16:32:25'),
(11,11,'2026-11-30','13:00:00','15:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','2026-11-29 16:32:26'),
(12,12,'2026-11-09','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','2026-11-29 16:32:26'),
(13,13,'2026-11-13','07:00:00','10:00:00','Gedung B Lt. 1 - F1.1.03','tersedia','2026-11-29 16:32:26'),
(14,14,'2026-11-10','08:00:00','10:00:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','2026-11-29 16:32:26'),
(15,15,'2026-11-30','13:00:00','16:00:00','Gedung B Lt. 1 - F1.1.03','tersedia','2026-11-29 16:32:26'),
(16,16,'2026-11-30','13:00:00','15:00:00','Online via Zoom','tersedia','2026-11-29 16:32:26'),
(17,17,'2026-11-04','13:00:00','15:00:00','Statistika 2','tersedia','2026-11-29 16:32:26'),
(18,18,'2026-11-26','08:00:00','11:00:00','Statistika 2','tersedia','2026-11-29 16:32:26'),
(19,19,'2026-11-04','08:00:00','10:00:00','Gedung B Lt. 1 - F1.1.03','tersedia','2026-11-29 16:32:26'),
(20,20,'2026-11-16','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','2026-11-29 16:32:26'),
(22,20,'2026-12-03','09:00:00','10:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','2026-11-29 16:48:29'),
(23,20,'2026-12-08','13:00:00','15:00:00','Ruang Dosen FMIPA lt. 2','tersedia','2026-11-29 16:48:29'),
(24,20,'2026-12-15','10:00:00','11:30:00','Online via Zoom','tersedia','2026-11-29 16:48:29'),
(25,20,'2026-12-18','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','2026-11-29 16:48:29'),
(26,16,'2026-12-03','09:00:00','10:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','2026-11-29 16:48:29'),
(27,16,'2026-12-08','13:00:00','15:00:00','Ruang Dosen FMIPA lt. 2','tersedia','2026-11-29 16:48:29'),
(28,16,'2026-12-15','10:00:00','11:30:00','Online via Zoom','tersedia','2026-11-29 16:48:29'),
(29,16,'2026-12-18','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','2026-11-29 16:48:29'),
(30,10,'2026-12-03','09:00:00','10:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','2026-11-29 16:48:29'),
(31,10,'2026-12-08','13:00:00','15:00:00','Ruang Dosen FMIPA lt. 2','tersedia','2026-11-29 16:48:29'),
(32,10,'2026-12-15','10:00:00','11:30:00','Online via Zoom','tersedia','2026-11-29 16:48:29'),
(33,10,'2026-12-18','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','2026-11-29 16:48:29'),
(34,6,'2026-12-03','09:00:00','10:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','2026-11-29 16:48:29'),
(35,6,'2026-12-08','13:00:00','15:00:00','Ruang Dosen FMIPA lt. 2','tersedia','2026-11-29 16:48:29'),
(36,6,'2026-12-15','10:00:00','11:30:00','Online via Zoom','tersedia','2026-11-29 16:48:29'),
(37,6,'2026-12-18','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','2026-11-29 16:48:29'),
(38,13,'2026-12-03','09:00:00','10:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','2026-11-29 16:48:29'),
(39,13,'2026-12-08','13:00:00','15:00:00','Ruang Dosen FMIPA lt. 2','tersedia','2026-11-29 16:48:29'),
(40,13,'2026-12-15','10:00:00','11:30:00','Online via Zoom','tersedia','2026-11-29 16:48:29'),
(41,13,'2026-12-18','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','2026-11-29 16:48:29'),
(42,2,'2026-12-03','09:00:00','10:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','2026-11-29 16:48:29'),
(43,2,'2026-12-08','13:00:00','15:00:00','Ruang Dosen FMIPA lt. 2','tersedia','2026-11-29 16:48:29'),
(44,2,'2026-12-15','10:00:00','11:30:00','Online via Zoom','tersedia','2026-11-29 16:48:29'),
(45,2,'2026-12-18','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','2026-11-29 16:48:29'),
(46,15,'2026-12-03','09:00:00','10:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','2026-11-29 16:48:29'),
(47,15,'2026-12-08','13:00:00','15:00:00','Ruang Dosen FMIPA lt. 2','tersedia','2026-11-29 16:48:29'),
(48,15,'2026-12-15','10:00:00','11:30:00','Online via Zoom','tersedia','2026-11-29 16:48:29'),
(49,15,'2026-12-18','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','2026-11-29 16:48:29'),
(50,19,'2026-12-03','09:00:00','10:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','2026-11-29 16:48:29'),
(51,19,'2026-12-08','13:00:00','15:00:00','Ruang Dosen FMIPA lt. 2','tersedia','2026-11-29 16:48:29'),
(52,19,'2026-12-15','10:00:00','11:30:00','Online via Zoom','tersedia','2026-11-29 16:48:29'),
(53,19,'2026-12-18','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','2026-11-29 16:48:29'),
(54,12,'2026-12-03','09:00:00','10:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','2026-11-29 16:48:29'),
(55,12,'2026-12-08','13:00:00','15:00:00','Ruang Dosen FMIPA lt. 2','tersedia','2026-11-29 16:48:29'),
(56,12,'2026-12-15','10:00:00','11:30:00','Online via Zoom','tersedia','2026-11-29 16:48:29'),
(57,12,'2026-12-18','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','2026-11-29 16:48:29'),
(58,11,'2026-12-03','09:00:00','10:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','2026-11-29 16:48:29'),
(59,11,'2026-12-08','13:00:00','15:00:00','Ruang Dosen FMIPA lt. 2','tersedia','2026-11-29 16:48:29'),
(60,11,'2026-12-15','10:00:00','11:30:00','Online via Zoom','tersedia','2026-11-29 16:48:29'),
(61,11,'2026-12-18','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','2026-11-29 16:48:29'),
(62,9,'2026-12-03','09:00:00','10:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','2026-11-29 16:48:29'),
(63,9,'2026-12-08','13:00:00','15:00:00','Ruang Dosen FMIPA lt. 2','tersedia','2026-11-29 16:48:29'),
(64,9,'2026-12-15','10:00:00','11:30:00','Online via Zoom','tersedia','2026-11-29 16:48:29'),
(65,9,'2026-12-18','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','2026-11-29 16:48:29'),
(66,18,'2026-12-03','09:00:00','10:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','2026-11-29 16:48:29'),
(67,18,'2026-12-08','13:00:00','15:00:00','Ruang Dosen FMIPA lt. 2','tersedia','2026-11-29 16:48:29'),
(68,18,'2026-12-15','10:00:00','11:30:00','Online via Zoom','tersedia','2026-11-29 16:48:29'),
(69,18,'2026-12-18','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','2026-11-29 16:48:29'),
(70,8,'2026-12-03','09:00:00','10:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','2026-11-29 16:48:29'),
(71,8,'2026-12-08','13:00:00','15:00:00','Ruang Dosen FMIPA lt. 2','tersedia','2026-11-29 16:48:29'),
(72,8,'2026-12-15','10:00:00','11:30:00','Online via Zoom','tersedia','2026-11-29 16:48:29'),
(73,8,'2026-12-18','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','2026-11-29 16:48:29'),
(74,7,'2026-12-03','09:00:00','10:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','2026-11-29 16:48:29'),
(75,7,'2026-12-08','13:00:00','15:00:00','Ruang Dosen FMIPA lt. 2','tersedia','2026-11-29 16:48:29'),
(76,7,'2026-12-15','10:00:00','11:30:00','Online via Zoom','tersedia','2026-11-29 16:48:29'),
(77,7,'2026-12-18','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','2026-11-29 16:48:29'),
(78,17,'2026-12-03','09:00:00','10:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','2026-11-29 16:48:29'),
(79,17,'2026-12-08','13:00:00','15:00:00','Ruang Dosen FMIPA lt. 2','tersedia','2026-11-29 16:48:29'),
(80,17,'2026-12-15','10:00:00','11:30:00','Online via Zoom','tersedia','2026-11-29 16:48:29'),
(81,17,'2026-12-18','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','2026-11-29 16:48:29'),
(82,5,'2026-12-03','09:00:00','10:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','2026-11-29 16:48:29'),
(83,5,'2026-12-08','13:00:00','15:00:00','Ruang Dosen FMIPA lt. 2','tersedia','2026-11-29 16:48:29'),
(84,5,'2026-12-15','10:00:00','11:30:00','Online via Zoom','tersedia','2026-11-29 16:48:29'),
(85,5,'2026-12-18','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','2026-11-29 16:48:29'),
(86,14,'2026-12-03','09:00:00','10:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','2026-11-29 16:48:29'),
(87,14,'2026-12-08','13:00:00','15:00:00','Ruang Dosen FMIPA lt. 2','tersedia','2026-11-29 16:48:29'),
(88,14,'2026-12-15','10:00:00','11:30:00','Online via Zoom','tersedia','2026-11-29 16:48:29'),
(89,14,'2026-12-18','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','2026-11-29 16:48:29');

COMMIT;
