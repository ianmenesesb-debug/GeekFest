import sqlite3
from database.connection import get_connection


def _is_sqlite(conn) -> bool:
    return isinstance(conn, sqlite3.Connection)


def _sql(conn, query: str) -> str:
    if _is_sqlite(conn):
        return query.replace("%s", "?")
    return query


def _executar(conn, query: str, params=(), dictionary: bool = False):
    if _is_sqlite(conn):
        cur = conn.cursor()
        cur.execute(_sql(conn, query), params)
        return cur, dictionary
    cur = conn.cursor(dictionary=dictionary)
    cur.execute(query, params)
    return cur, False


def _fetchone_dict(cur, as_dict: bool):
    row = cur.fetchone()
    if row is None:
        return None
    if as_dict and isinstance(row, sqlite3.Row):
        return dict(row)
    return row


def _fetchall_dict(cur, as_dict: bool):
    rows = cur.fetchall()
    if as_dict:
        return [dict(r) if isinstance(r, sqlite3.Row) else r for r in rows]
    return rows


def listar_atracoes(categoria: str | None = None):
    conn = get_connection()
    cur = None
    try:
        if categoria and categoria != "Todas":
            cur, as_dict = _executar(
                conn,
                "SELECT * FROM atracoes WHERE categoria = %s ORDER BY id DESC",
                (categoria,),
                dictionary=True,
            )
        else:
            cur, as_dict = _executar(
                conn,
                "SELECT * FROM atracoes ORDER BY id DESC",
                dictionary=True,
            )
        return _fetchall_dict(cur, as_dict)
    finally:
        if cur is not None:
            cur.close()
        conn.close()


def buscar_atracao_por_id(atracao_id: int):
    conn = get_connection()
    cur = None
    try:
        cur, as_dict = _executar(
            conn,
            "SELECT * FROM atracoes WHERE id = %s",
            (atracao_id,),
            dictionary=True,
        )
        return _fetchone_dict(cur, as_dict)
    finally:
        if cur is not None:
            cur.close()
        conn.close()


def criar_atracao(dados: dict):
    conn = get_connection()
    cur = None
    try:
        cur, _ = _executar(
            conn,
            """
            INSERT INTO atracoes
                (titulo, descricao, categoria, local_sala, horario, vagas_ocupadas, limite_vagas, preco, chave_pix, criador_id)
            VALUES (%s, %s, %s, %s, %s, 0, %s, %s, %s, %s)
            """,
            (
                dados["titulo"],
                dados["descricao"],
                dados["categoria"],
                dados["local_sala"],
                dados["horario"],
                dados["limite_vagas"],
                dados["preco"],
                dados.get("chave_pix"),
                dados["criador_id"],
            ),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        if cur is not None:
            cur.close()
        conn.close()


def atualizar_atracao(atracao_id: int, dados: dict):
    conn = get_connection()
    cur = None
    try:
        cur, _ = _executar(
            conn,
            """
            UPDATE atracoes
            SET titulo = %s, descricao = %s, categoria = %s,
                local_sala = %s, horario = %s, limite_vagas = %s,
                preco = %s, chave_pix = %s
            WHERE id = %s
            """,
            (
                dados["titulo"],
                dados["descricao"],
                dados["categoria"],
                dados["local_sala"],
                dados["horario"],
                dados["limite_vagas"],
                dados["preco"],
                dados.get("chave_pix"),
                atracao_id,
            ),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        if cur is not None:
            cur.close()
        conn.close()


def excluir_atracao(atracao_id: int):
    conn = get_connection()
    cur = None
    try:
        cur, _ = _executar(
            conn,
            "DELETE FROM atracoes WHERE id = %s",
            (atracao_id,),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        if cur is not None:
            cur.close()
        conn.close()


def atualizar_vagas_ocupadas(atracao_id: int, novas_vagas: int):
    conn = get_connection()
    cur = None
    try:
        cur, _ = _executar(
            conn,
            "UPDATE atracoes SET vagas_ocupadas = %s WHERE id = %s",
            (max(0, novas_vagas), atracao_id),
        )
        conn.commit()
    finally:
        if cur is not None:
            cur.close()
        conn.close()