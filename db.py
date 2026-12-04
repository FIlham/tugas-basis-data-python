import re
from pathlib import Path

import pymysql
from flask import current_app, g

BASE_DIR = Path(__file__).resolve().parent
SCHEMA_SQL = BASE_DIR / "db_perpustakaan.sql"
SEED_SQL = BASE_DIR / "db_seed_perpustakaan.sql"


class GagalProses(Exception):
    pass


def get_db():
    if "db" not in g:
        g.db = pymysql.connect(
            host=current_app.config["DB_HOST"],
            port=current_app.config["DB_PORT"],
            user=current_app.config["DB_USER"],
            password=current_app.config["DB_PASSWORD"],
            database=current_app.config["DB_NAME"],
            charset="utf8mb4",
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=False,
        )

    return g.db


def close_db(e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def _quote_identifier(name):
    return "`" + name.replace("`", "``") + "`"


def _server_connection(app):
    return pymysql.connect(
        host=app.config["DB_HOST"],
        port=app.config["DB_PORT"],
        user=app.config["DB_USER"],
        password=app.config["DB_PASSWORD"],
        charset="utf8mb4",
        autocommit=True,
    )


def _execute_sql_script(db, sql):
    sql = re.sub(r"(?m)^\s*--.*$", "", sql)

    with db.cursor() as cur:
        for raw_statement in sql.split(";"):
            statement = raw_statement.strip()
            if not statement:
                continue

            first_word = statement.split(None, 1)[0].upper()
            if first_word == "USE":
                continue
            if statement.upper().startswith("CREATE DATABASE"):
                continue

            cur.execute(statement)


def init_db(app):
    db_name = app.config["DB_NAME"]

    server = _server_connection(app)
    try:
        with server.cursor() as cur:
            cur.execute(
                "CREATE DATABASE IF NOT EXISTS "
                + _quote_identifier(db_name)
                + " CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
    finally:
        server.close()

    db = get_db()
    try:
        _execute_sql_script(db, SCHEMA_SQL.read_text(encoding="utf-8"))
        _execute_sql_script(db, SEED_SQL.read_text(encoding="utf-8"))
        db.commit()
    except Exception:
        db.rollback()
        raise


def init_app(app):
    app.teardown_appcontext(close_db)

    if not app.config.get("TESTING") and app.config.get("AUTO_SEED", True):
        with app.app_context():
            init_db(app)
