from app import create_app
from db import _execute_sql_script
from routes.buku import validasi_buku


def test_root_redirects_to_buku():
    app = create_app({"TESTING": True, "SECRET_KEY": "test"})
    response = app.test_client().get("/")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/buku/")


def test_id_buku_format_is_validated():
    errors, _ = validasi_buku(
        {"id_buku": "X1", "judul": "Judul", "pengarang": "Pengarang", "stok": "1"}
    )

    assert any("format Bxxx" in error for error in errors)


def test_post_without_csrf_is_rejected():
    app = create_app({"TESTING": True, "SECRET_KEY": "test"})
    response = app.test_client().post("/buku/tambah", data={})

    assert response.status_code == 400


def test_sql_script_skips_database_controls_and_splits_statements():
    executed = []

    class Cursor:
        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            return False

        def execute(self, statement):
            executed.append(statement)

    class DB:
        def cursor(self):
            return Cursor()

    sql = """
    -- komentar
    CREATE DATABASE IF NOT EXISTS db_perpustakaan;
    USE db_perpustakaan;
    CREATE TABLE t (id INT);
    INSERT INTO t VALUES (1);
    """

    _execute_sql_script(DB(), sql)

    assert executed == ["CREATE TABLE t (id INT)", "INSERT INTO t VALUES (1)"]
