import os
import re
import sqlite3
from pathlib import Path
from config import Config

try:
    import mysql.connector
except ImportError:
    mysql = None

BASE_DIR = Path(__file__).resolve().parent.parent
SQLITE_PATH = Path(os.getenv("SQLITE_PATH", BASE_DIR / "database" / "geekfest.db"))
SCHEMA_PATH = BASE_DIR / "database" / "schema.sql"
_SQLITE_INITIALIZED = False


def _usar_sqlite() -> bool:
    if getattr(Config, "USE_SQLITE", False):
        return True
    return os.getenv("USE_SQLITE", "").strip().lower() in {"1", "true", "yes"}


def _schema_mysql_para_sqlite(sql_text: str) -> str:
    sql = re.sub(r"--[^\n]*", "", sql_text)
    sql = re.sub(r"/\*.*?\*/", "", sql, flags=re.DOTALL)

    # Remove comandos exclusivos de criação/seleção de database no MySQL
    sql = re.sub(
        r"CREATE\s+DATABASE\s+IF\s+NOT\s+EXISTS\s+\w+[^;]*;",
        "",
        sql,
        flags=re.IGNORECASE,
    )
    sql = re.sub(r"\bUSE\s+\w+\s*;", "", sql, flags=re.IGNORECASE)

    # Ajusta chave primária autoincremental e inserts ignorados para SQLite
    sql = re.sub(
        r"\bINT\s+AUTO_INCREMENT\s+PRIMARY\s+KEY\b",
        "INTEGER PRIMARY KEY AUTOINCREMENT",
        sql,
        flags=re.IGNORECASE,
    )
    sql = re.sub(r"\bAUTO_INCREMENT\b", "AUTOINCREMENT", sql, flags=re.IGNORECASE)
    sql = re.sub(
        r"\bINSERT\s+IGNORE\s+INTO\b",
        "INSERT OR IGNORE INTO",
        sql,
        flags=re.IGNORECASE,
    )

    # Ajusta tipos e opções de tabela específicos do MySQL
    sql = re.sub(r"\bDECIMAL\s*\(\s*\d+\s*,\s*\d+\s*\)", "REAL", sql, flags=re.IGNORECASE)
    sql = re.sub(r"\bDATETIME\b|\bTIMESTAMP\b", "TEXT", sql, flags=re.IGNORECASE)
    sql = re.sub(r"\bBOOLEAN\b", "INTEGER", sql, flags=re.IGNORECASE)
    sql = re.sub(r"\)\s*ENGINE\s*=\s*\w+[^;]*;", ");", sql, flags=re.IGNORECASE)
    return sql


def _inicializar_sqlite(conn: sqlite3.Connection) -> None:
    global _SQLITE_INITIALIZED
    if _SQLITE_INITIALIZED:
        return
    if SCHEMA_PATH.exists():
        raw_sql = SCHEMA_PATH.read_text(encoding="utf-8")
        sqlite_sql = _schema_mysql_para_sqlite(raw_sql)
        for comando in sqlite_sql.split(";"):
            stmt = comando.strip()
            if stmt:
                conn.execute(stmt)
        conn.commit()
    _SQLITE_INITIALIZED = True


def get_connection():
    if _usar_sqlite():
        SQLITE_PATH.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(SQLITE_PATH), check_same_thread=False)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        _inicializar_sqlite(conn)
        return conn

    if mysql is None:
        raise RuntimeError(
            "mysql-connector-python não está instalado e USE_SQLITE não está ativado."
        )

    return mysql.connector.connect(
        host=Config.MYSQL_HOST,
        port=Config.MYSQL_PORT,
        user=Config.MYSQL_USER,
        password=Config.MYSQL_PASSWORD,
        database=Config.MYSQL_DATABASE,
    )