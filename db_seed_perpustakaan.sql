-- Seed contoh untuk db_perpustakaan. Bukan Lampiran A original.
-- Jalankan SETELAH schema db_perpustakaan.sql. Aman untuk DB baru; tidak menghapus data.
-- PRD: data awal tidak mengurangi stok untuk 4 buku yang sedang dipinjam.
-- Total: 6 anggota, 7 buku, 12 peminjaman, 4 masih dipinjam.

USE db_perpustakaan;

START TRANSACTION;

INSERT IGNORE INTO anggota (id_anggota, nama, alamat, tgl_daftar) VALUES
    ('A001', 'Siti Aminah', NULL, CURDATE()),
    ('A002', 'Budi Santoso', NULL, CURDATE()),
    ('A003', 'Dewi Lestari', NULL, CURDATE()),
    ('A004', 'Agus Salim', NULL, CURDATE()),
    ('A005', 'Rizky Maulana', NULL, CURDATE()),
    ('A006', 'Nadia Putri', NULL, CURDATE());

INSERT IGNORE INTO buku (id_buku, judul, pengarang, penerbit, tahun_terbit, stok) VALUES
    ('B001', 'Basis Data', 'Pengarang B001', NULL, NULL, 3),
    ('B002', 'Pemrograman Web', 'Pengarang B002', NULL, NULL, 4),
    ('B003', 'Algoritma Munir', 'Munir', NULL, NULL, 5),
    ('B004', 'Sistem Informasi', 'Pengarang B004', NULL, NULL, 2),
    ('B005', 'Jaringan Komputer', 'Pengarang B005', NULL, NULL, 5),
    ('B006', 'Pengantar SQL', 'Pengarang B006', NULL, NULL, 1),
    ('B007', 'Pemrograman Munir', 'Munir', NULL, NULL, 7);

INSERT IGNORE INTO peminjaman (id_pinjam, id_anggota, id_buku, tgl_pinjam, tgl_kembali, status) VALUES
    (1, 'A001', 'B001', DATE_SUB(CURDATE(), INTERVAL 30 DAY), DATE_SUB(CURDATE(), INTERVAL 23 DAY), 'kembali'),
    (2, 'A002', 'B002', DATE_SUB(CURDATE(), INTERVAL 29 DAY), DATE_SUB(CURDATE(), INTERVAL 22 DAY), 'kembali'),
    (3, 'A003', 'B003', DATE_SUB(CURDATE(), INTERVAL 28 DAY), DATE_SUB(CURDATE(), INTERVAL 21 DAY), 'kembali'),
    (4, 'A004', 'B004', DATE_SUB(CURDATE(), INTERVAL 27 DAY), DATE_SUB(CURDATE(), INTERVAL 20 DAY), 'kembali'),
    (5, 'A005', 'B005', DATE_SUB(CURDATE(), INTERVAL 26 DAY), DATE_SUB(CURDATE(), INTERVAL 19 DAY), 'kembali'),
    (6, 'A006', 'B006', DATE_SUB(CURDATE(), INTERVAL 25 DAY), DATE_SUB(CURDATE(), INTERVAL 18 DAY), 'kembali'),
    (7, 'A001', 'B007', DATE_SUB(CURDATE(), INTERVAL 24 DAY), DATE_SUB(CURDATE(), INTERVAL 17 DAY), 'kembali'),
    (8, 'A002', 'B001', DATE_SUB(CURDATE(), INTERVAL 23 DAY), DATE_SUB(CURDATE(), INTERVAL 16 DAY), 'kembali'),
    (9, 'A001', 'B001', DATE_SUB(CURDATE(), INTERVAL 10 DAY), NULL, 'dipinjam'),
    (10, 'A002', 'B002', DATE_SUB(CURDATE(), INTERVAL 9 DAY), NULL, 'dipinjam'),
    (11, 'A005', 'B003', DATE_SUB(CURDATE(), INTERVAL 8 DAY), NULL, 'dipinjam'),
    (12, 'A004', 'B004', DATE_SUB(CURDATE(), INTERVAL 7 DAY), NULL, 'dipinjam');

COMMIT;

ALTER TABLE peminjaman AUTO_INCREMENT = 13;
