import re

import pymysql.err
from flask import Blueprint, flash, redirect, render_template, request, url_for

from db import GagalProses, get_db

bp = Blueprint("buku", __name__, url_prefix="/buku")

ID_BUKU_RE = re.compile(r"^B\d{3}$")


def _angka(teks, nama, wajib=False, minimum=None, maksimum=None):
    teks = "" if teks is None else str(teks).strip()
    if not teks:
        if wajib:
            return None, f"{nama} wajib diisi."
        return None, None

    try:
        angka = int(teks)
    except ValueError:
        return None, f"{nama} harus angka."

    if minimum is not None and angka < minimum:
        return None, f"{nama} minimal {minimum}."
    if maksimum is not None and angka > maksimum:
        return None, f"{nama} maksimal {maksimum}."

    return angka, None


def validasi_buku(form, id_buku_override=None, id_buku_required=True):
    errors = []
    id_buku = id_buku_override if id_buku_override is not None else form.get("id_buku", "")
    id_buku = (id_buku or "").strip()

    if id_buku_required:
        if not id_buku:
            errors.append("ID buku wajib diisi.")
        elif not ID_BUKU_RE.fullmatch(id_buku):
            errors.append("ID buku format Bxxx, contoh B001.")

    judul = (form.get("judul") or "").strip()
    pengarang = (form.get("pengarang") or "").strip()
    penerbit = (form.get("penerbit") or "").strip() or None

    if not judul:
        errors.append("Judul wajib diisi.")
    if not pengarang:
        errors.append("Pengarang wajib diisi.")

    tahun_terbit, error_tahun = _angka(
        form.get("tahun_terbit"), "Tahun terbit", minimum=1900, maksimum=2100
    )
    if error_tahun:
        errors.append(error_tahun)

    stok, error_stok = _angka(form.get("stok"), "Stok", wajib=True, minimum=0)
    if error_stok:
        errors.append(error_stok)

    data = {
        "id_buku": id_buku,
        "judul": judul,
        "pengarang": pengarang,
        "penerbit": penerbit,
        "tahun_terbit": tahun_terbit,
        "stok": stok,
    }

    return errors, data


@bp.get("/")
def index():
    q = (request.args.get("q") or "").strip()
    sql = "SELECT id_buku, judul, pengarang, penerbit, tahun_terbit, stok FROM buku"
    params = []

    if q:
        sql += " WHERE judul LIKE %s OR pengarang LIKE %s"
        params.extend([f"%{q}%", f"%{q}%"])

    sql += " ORDER BY id_buku"

    with get_db().cursor() as cur:
        cur.execute(sql, params)
        buku = cur.fetchall()

    return render_template("buku/index.html", buku=buku, q=q)


@bp.route("/tambah", methods=["GET", "POST"])
def tambah():
    form = request.form if request.method == "POST" else {}

    if request.method == "POST":
        errors, data = validasi_buku(form)
        if not errors:
            db = get_db()
            try:
                with db.cursor() as cur:
                    cur.execute(
                        """
                        INSERT INTO buku
                            (id_buku, judul, pengarang, penerbit, tahun_terbit, stok)
                        VALUES (%s, %s, %s, %s, %s, %s)
                        """,
                        (
                            data["id_buku"],
                            data["judul"],
                            data["pengarang"],
                            data["penerbit"],
                            data["tahun_terbit"],
                            data["stok"],
                        ),
                    )
                db.commit()
                flash("Buku berhasil ditambahkan.", "success")
                return redirect(url_for("buku.index"))
            except pymysql.err.IntegrityError as e:
                db.rollback()
                if e.args[0] == 1062:
                    flash("ID buku sudah digunakan.", "danger")
                else:
                    flash("Terjadi kesalahan basis data. Coba lagi.", "danger")
                return redirect(url_for("buku.tambah"))
            except pymysql.MySQLError:
                db.rollback()
                flash("Terjadi kesalahan basis data. Coba lagi.", "danger")
                return redirect(url_for("buku.tambah"))
    else:
        errors = []

    return render_template("buku/form.html", buku=None, form=form, errors=errors)


@bp.route("/<id_buku>/edit", methods=["GET", "POST"])
def edit(id_buku):
    db = get_db()
    id_buku = id_buku.strip()

    with db.cursor() as cur:
        cur.execute(
            "SELECT id_buku, judul, pengarang, penerbit, tahun_terbit, stok FROM buku WHERE id_buku = %s",
            (id_buku,),
        )
        buku = cur.fetchone()

    if not buku:
        flash("Data tidak ditemukan.", "warning")
        return redirect(url_for("buku.index"))

    form = request.form if request.method == "POST" else buku

    if request.method == "POST":
        # ID dari URL, bukan body form. readonly di UI bukan satu-satunya pengaman.
        errors, data = validasi_buku(form, id_buku_override=id_buku, id_buku_required=False)
        if not errors:
            try:
                with db.cursor() as cur:
                    cur.execute(
                        """
                        UPDATE buku
                        SET judul = %s, pengarang = %s, penerbit = %s,
                            tahun_terbit = %s, stok = %s
                        WHERE id_buku = %s
                        """,
                        (
                            data["judul"],
                            data["pengarang"],
                            data["penerbit"],
                            data["tahun_terbit"],
                            data["stok"],
                            id_buku,
                        ),
                    )
                db.commit()
                flash("Buku berhasil diperbarui.", "success")
                return redirect(url_for("buku.index"))
            except GagalProses as e:
                db.rollback()
                flash(str(e), "warning")
                return redirect(url_for("buku.index"))
            except pymysql.err.IntegrityError:
                db.rollback()
                flash("Terjadi kesalahan basis data. Coba lagi.", "danger")
                return redirect(url_for("buku.edit", id_buku=id_buku))
            except pymysql.MySQLError:
                db.rollback()
                flash("Terjadi kesalahan basis data. Coba lagi.", "danger")
                return redirect(url_for("buku.edit", id_buku=id_buku))
    else:
        errors = []

    return render_template("buku/form.html", buku=buku, form=form, errors=errors)


@bp.post("/<id_buku>/hapus")
def hapus(id_buku):
    db = get_db()

    try:
        with db.cursor() as cur:
            cur.execute("DELETE FROM buku WHERE id_buku = %s", (id_buku,))
            if cur.rowcount == 0:
                raise GagalProses("Data tidak ditemukan.")
        db.commit()
        flash("Buku berhasil dihapus.", "success")
    except GagalProses as e:
        db.rollback()
        flash(str(e), "warning")
    except pymysql.err.IntegrityError as e:
        db.rollback()
        if e.args[0] == 1451:
            flash("Buku tidak dapat dihapus karena punya riwayat peminjaman.", "danger")
        else:
            flash("Terjadi kesalahan basis data. Coba lagi.", "danger")
    except pymysql.MySQLError:
        db.rollback()
        flash("Terjadi kesalahan basis data. Coba lagi.", "danger")

    return redirect(url_for("buku.index"))
