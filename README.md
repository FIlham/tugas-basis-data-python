# Aplikasi CRUD Perpustakaan (Flask)

## Biodata

- Nama: Marsheila Helsa Savera
- Kelas: 2026E
- NIM: 20691397159

Sistem informasi perpustakaan Flask + PyMySQL + Jinja2. CRUD **Buku**, **Peminjaman**, SQL langsung, MySQL/MariaDB InnoDB. Anggota CRUD di luar scope; anggota hanya dari tabel `anggota`.

## Windows 10

Syarat: Python 3.10+, MySQL/MariaDB berjalan, user DB valid. Tidak perlu `sudo`, `mariadb` CLI, atau shell Linux.

```bat
cd /d C:\path\ke\basdatcacapython

rem sekali saja
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

rem opsional, kalau bukan root tanpa password
set DB_HOST=127.0.0.1
set DB_PORT=3306
set DB_USER=root
set DB_PASSWORD=
set DB_NAME=db_perpustakaan
set SECRET_KEY=ganti-dengan-kunci-rahasia

rem tiap kali run
python app.py
```

Buka `http://127.0.0.1:5000`. `/` redirect ke `/buku/`. `SECRET_KEY` jangan commit nilai asli. `.venv` tidak di-commit.

## Seed otomatis

Saat startup app membuat `db_perpustakaan`, membuat tabel, lalu menjalankan `db_perpustakaan.sql` + `db_seed_perpustakaan.sql`. Idempotent: `CREATE ... IF NOT EXISTS`, `INSERT IGNORE`, tidak `DELETE`, data tidak kosong. Tidak perlu run SQL manual.

Seed contoh: 6 `anggota`, 7 `buku`, 12 `peminjaman`, 4 `dipinjam`. **Bukan Lampiran A original.** Data existing tidak dioverwrite. PRD dipertahankan: stok awal tidak dikurangi untuk 4 dipinjam. `A006` Nadia Putri, `B003`/`B007` pengarang Munir, `B007` stok 7, `B006` stok 1. User DB butuh hak `CREATE DATABASE`, `CREATE`, `ALTER`, `INDEX`, `REFERENCES`, `SELECT`, `INSERT`, `UPDATE`, `DELETE`.

## Keamanan

Parameterized SQL, Jinja autoescape, POST-only mutation, CSRF semua POST, `SECRET_KEY` env, session `HttpOnly` + `SameSite=Lax`, debug default off, no raw DB error. No auth + no production hardening.

## Test

```bat
.venv\Scripts\python.exe -m pytest -q
```
