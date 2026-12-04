from datetime import date

import pymysql.err
from flask import Blueprint, flash, redirect, render_template, request, url_for

from db import GagalProses, get_db

bp = Blueprint("peminjaman", __name__, url_prefix="/peminjaman")

STATUS_FILTER = {"semua", "dipinjam", "kembali"}


def _tanggal(teks, nama):
    teks = (teks or "").strip()
    if not teks:
        return None, f"{nama} wajib diisi."

    try:
        nilai = date.fromisoformat(teks)
    except ValueError:
        return None, f"{nama} harus tanggal format YYYY-MM-DD."

    return nilai, None


def _rollback(db):
    db.rollback()


def _pesan_db(e):
    if isinstance(e, pymysql.err.IntegrityError) and e.args[0] == 1452:
        return "Anggota atau buku tidak ditemukan."
    return "Terjadi kesalahan basis data. Coba lagi."


@bp.get("/")
def index():
    status = request.args.get("status", "semua")
    if status not in STATUS_FILTER:
        status = "semua"

    sql = """
        SELECT
            p.id_pinjam,
            p.id_anggota,
            a.nama AS nama_anggota,
            p.id_buku,
            b.judul,
            p.tgl_pinjam,
            p.tgl_kembali,
            p.status,
            GREATEST(DATEDIFF(CURDATE(), p.tgl_pinjam) - 7, 0) AS terlambat
        FROM peminjaman p
        INNER JOIN anggota a ON a.id_anggota = p.id_anggota
        INNER JOIN buku b ON b.id_buku = p.id_buku
    """
    params = []

    if status != "semua":
        sql += " WHERE p.status = %s"
        params.append(status)

    sql += " ORDER BY p.tgl_pinjam DESC, p.id_pinjam DESC"

    with get_db().cursor() as cur:
        cur.execute(sql, params)
        peminjaman = cur.fetchall()

    return render_template("peminjaman/index.html", peminjaman=peminjaman, status=status)


@bp.route("/tambah", methods=["GET", "POST"])
def tambah():
    db = get_db()
    form = request.form if request.method == "POST" else {}

    with db.cursor() as cur:
        cur.execute("SELECT id_anggota, nama FROM anggota ORDER BY id_anggota")
        anggota = cur.fetchall()
        cur.execute(
            "SELECT id_buku, judul, stok FROM buku WHERE stok > 0 ORDER BY id_buku"
        )
        buku = cur.fetchall()

    today = date.today().isoformat()

    if request.method == "POST":
        errors = []
        id_anggota = (form.get("id_anggota") or "").strip()
        id_buku = (form.get("id_buku") or "").strip()
        tgl_pinjam, error_tgl = _tanggal(form.get("tgl_pinjam"), "Tanggal pinjam")

        if not id_anggota:
            errors.append("Anggota wajib dipilih.")
        if not id_buku:
            errors.append("Buku wajib dipilih.")
        if error_tgl:
            errors.append(error_tgl)
        elif tgl_pinjam > date.today():
            errors.append("Tanggal pinjam tidak boleh masa depan.")

        if not errors:
            try:
                with db.cursor() as cur:
                    cur.execute(
                        "SELECT id_anggota FROM anggota WHERE id_anggota = %s FOR UPDATE",
                        (id_anggota,),
                    )
                    if not cur.fetchone():
                        raise GagalProses("Anggota tidak ditemukan.")

                    cur.execute(
                        "SELECT id_buku, stok FROM buku WHERE id_buku = %s FOR UPDATE",
                        (id_buku,),
                    )
                    buku_row = cur.fetchone()
                    if not buku_row:
                        raise GagalProses("Buku tidak ditemukan.")
                    if buku_row["stok"] < 1:
                        raise GagalProses("Stok buku habis.")

                    cur.execute(
                        """
                        INSERT INTO peminjaman
                            (id_anggota, id_buku, tgl_pinjam, tgl_kembali, status)
                        VALUES (%s, %s, %s, NULL, 'dipinjam')
                        """,
                        (id_anggota, id_buku, tgl_pinjam),
                    )
                    cur.execute(
                        "UPDATE buku SET stok = stok - 1 WHERE id_buku = %s AND stok >= 1",
                        (id_buku,),
                    )
                    if cur.rowcount != 1:
                        raise GagalProses("Stok buku habis.")

                db.commit()
                flash("Peminjaman berhasil dicatat.", "success")
                return redirect(url_for("peminjaman.index"))
            except GagalProses as e:
                _rollback(db)
                flash(str(e), "warning")
                return redirect(url_for("peminjaman.tambah"))
            except pymysql.err.IntegrityError as e:
                _rollback(db)
                flash(_pesan_db(e), "danger")
                return redirect(url_for("peminjaman.tambah"))
            except pymysql.MySQLError:
                _rollback(db)
                flash("Terjadi kesalahan basis data. Coba lagi.", "danger")
                return redirect(url_for("peminjaman.tambah"))
    else:
        errors = []

    return render_template(
        "peminjaman/form.html",
        anggota=anggota,
        buku=buku,
        form=form,
        errors=errors,
        today=today,
    )


@bp.post("/<int:id>/kembalikan")
def kembalikan(id):
    db = get_db()

    try:
        with db.cursor() as cur:
            cur.execute(
                "SELECT id_pinjam, id_buku, status FROM peminjaman WHERE id_pinjam = %s FOR UPDATE",
                (id,),
            )
            pinjam = cur.fetchone()
            if not pinjam:
                raise GagalProses("Data tidak ditemukan.")
            if pinjam["status"] != "dipinjam":
                raise GagalProses("Transaksi sudah dikembalikan.")

            cur.execute(
                "SELECT id_buku FROM buku WHERE id_buku = %s FOR UPDATE",
                (pinjam["id_buku"],),
            )
            if not cur.fetchone():
                raise GagalProses("Buku tidak ditemukan.")

            cur.execute(
                """
                UPDATE peminjaman
                SET status = 'kembali', tgl_kembali = CURDATE()
                WHERE id_pinjam = %s AND status = 'dipinjam'
                """,
                (id,),
            )
            if cur.rowcount != 1:
                raise GagalProses("Transaksi sudah dikembalikan.")

            cur.execute(
                "UPDATE buku SET stok = stok + 1 WHERE id_buku = %s",
                (pinjam["id_buku"],),
            )
            if cur.rowcount != 1:
                raise GagalProses("Buku tidak ditemukan.")

        db.commit()
        flash("Buku berhasil dikembalikan.", "success")
    except GagalProses as e:
        _rollback(db)
        flash(str(e), "warning")
    except pymysql.err.IntegrityError:
        _rollback(db)
        flash("Terjadi kesalahan basis data. Coba lagi.", "danger")
    except pymysql.MySQLError:
        _rollback(db)
        flash("Terjadi kesalahan basis data. Coba lagi.", "danger")

    return redirect(url_for("peminjaman.index"))


@bp.post("/<int:id>/hapus")
def hapus(id):
    db = get_db()

    try:
        with db.cursor() as cur:
            cur.execute(
                "SELECT id_pinjam, id_buku, status FROM peminjaman WHERE id_pinjam = %s FOR UPDATE",
                (id,),
            )
            pinjam = cur.fetchone()
            if not pinjam:
                raise GagalProses("Data tidak ditemukan.")

            if pinjam["status"] == "dipinjam":
                cur.execute(
                    "SELECT id_buku FROM buku WHERE id_buku = %s FOR UPDATE",
                    (pinjam["id_buku"],),
                )
                if not cur.fetchone():
                    raise GagalProses("Buku tidak ditemukan.")

                cur.execute(
                    "UPDATE buku SET stok = stok + 1 WHERE id_buku = %s",
                    (pinjam["id_buku"],),
                )
                if cur.rowcount != 1:
                    raise GagalProses("Buku tidak ditemukan.")

            cur.execute("DELETE FROM peminjaman WHERE id_pinjam = %s", (id,))
            if cur.rowcount != 1:
                raise GagalProses("Data tidak ditemukan.")

        db.commit()
        flash("Transaksi peminjaman berhasil dihapus.", "success")
    except GagalProses as e:
        _rollback(db)
        flash(str(e), "warning")
    except pymysql.err.IntegrityError:
        _rollback(db)
        flash("Terjadi kesalahan basis data. Coba lagi.", "danger")
    except pymysql.MySQLError:
        _rollback(db)
        flash("Terjadi kesalahan basis data. Coba lagi.", "danger")

    return redirect(url_for("peminjaman.index"))
