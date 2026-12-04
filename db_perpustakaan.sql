-- Schema minimal sesuai PRD. Tidak menghapus atau mengisi ulang data existing.
-- Lampiran A db_perpustakaan.sql asli tidak tersedia di workspace; ini bukan seed lengkap.

CREATE DATABASE IF NOT EXISTS db_perpustakaan
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE db_perpustakaan;

CREATE TABLE IF NOT EXISTS anggota (
    id_anggota CHAR(4) NOT NULL,
    nama VARCHAR(100) NOT NULL,
    alamat VARCHAR(255) NULL,
    tgl_daftar DATE NULL,
    PRIMARY KEY (id_anggota)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS buku (
    id_buku CHAR(4) NOT NULL,
    judul VARCHAR(200) NOT NULL,
    pengarang VARCHAR(100) NOT NULL,
    penerbit VARCHAR(100) NULL,
    tahun_terbit SMALLINT NULL,
    stok INT NOT NULL DEFAULT 0,
    PRIMARY KEY (id_buku)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS peminjaman (
    id_pinjam INT NOT NULL AUTO_INCREMENT,
    id_anggota CHAR(4) NOT NULL,
    id_buku CHAR(4) NOT NULL,
    tgl_pinjam DATE NOT NULL,
    tgl_kembali DATE NULL,
    status ENUM('dipinjam', 'kembali') NOT NULL DEFAULT 'dipinjam',
    PRIMARY KEY (id_pinjam),
    KEY idx_peminjaman_anggota (id_anggota),
    KEY idx_peminjaman_buku (id_buku),
    KEY idx_peminjaman_status_tgl (status, tgl_pinjam),
    CONSTRAINT fk_peminjaman_anggota
        FOREIGN KEY (id_anggota) REFERENCES anggota (id_anggota)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_peminjaman_buku
        FOREIGN KEY (id_buku) REFERENCES buku (id_buku)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
