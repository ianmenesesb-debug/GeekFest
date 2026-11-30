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


def buscar_inscricao_usuario_atracao(usuario_id: int, atracao_id: int):
    conn = get_connection()
    cur = None
    try:
        cur, as_dict = _executar(
            conn,
            """
            SELECT i.*, a.titulo AS atracao_titulo, a.local_sala, a.horario,
                   u.nome AS participante_nome, u.nickname_geek AS participante_nickname, u.email AS participante_email
            FROM inscricoes i
            JOIN atracoes a ON a.id = i.atracao_id
            JOIN usuarios u ON u.id = i.usuario_id
            WHERE i.usuario_id = %s AND i.atracao_id = %s
            """,
            (usuario_id, atracao_id),
            dictionary=True,
        )
        return _fetchone_dict(cur, as_dict)
    finally:
        if cur is not None:
            cur.close()
        conn.close()


def listar_inscricoes_usuario(usuario_id: int):
    conn = get_connection()
    cur = None
    try:
        cur, as_dict = _executar(
            conn,
            """
            SELECT i.*, a.titulo AS atracao_titulo, a.local_sala, a.horario,
                   u.nome AS participante_nome, u.nickname_geek AS participante_nickname, u.email AS participante_email
            FROM inscricoes i
            JOIN atracoes a ON a.id = i.atracao_id
            JOIN usuarios u ON u.id = i.usuario_id
            WHERE i.usuario_id = %s
            ORDER BY i.id DESC
            """,
            (usuario_id,),
            dictionary=True,
        )
        return _fetchall_dict(cur, as_dict)
    finally:
        if cur is not None:
            cur.close()
        conn.close()


def listar_por_atracao_e_status(atracao_id: int, status: str):
    conn = get_connection()
    cur = None
    try:
        cur, as_dict = _executar(
            conn,
            """
            SELECT i.*, a.titulo AS atracao_titulo, a.local_sala, a.horario,
                   u.nome AS participante_nome, u.nickname_geek AS participante_nickname, u.email AS participante_email
            FROM inscricoes i
            JOIN atracoes a ON a.id = i.atracao_id
            JOIN usuarios u ON u.id = i.usuario_id
            WHERE i.atracao_id = %s AND i.status = %s
            ORDER BY i.id ASC
            """,
            (atracao_id, status),
            dictionary=True,
        )
        return _fetchall_dict(cur, as_dict)
    finally:
        if cur is not None:
            cur.close()
        conn.close()


def buscar_inscricao_por_id(inscricao_id: int):
    conn = get_connection()
    cur = None
    try:
        cur, as_dict = _executar(
            conn,
            "SELECT * FROM inscricoes WHERE id = %s",
            (inscricao_id,),
            dictionary=True,
        )
        return _fetchone_dict(cur, as_dict)
    finally:
        if cur is not None:
            cur.close()
        conn.close()


def criar_inscricao(dados: dict):
    conn = get_connection()
    cur = None
    try:
        cur, _ = _executar(
            conn,
            """
            INSERT INTO inscricoes
                (codigo_comprovante, atracao_id, usuario_id, status, status_pagamento, valor_pago)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (
                dados["codigo_comprovante"],
                dados["atracao_id"],
                dados["usuario_id"],
                dados["status"],
                dados["status_pagamento"],
                dados["valor_pago"],
            ),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        if cur is not None:
            cur.close()
        conn.close()


def promover_inscricao(inscricao_id: int, status_pagamento: str):
    conn = get_connection()
    cur = None
    try:
        cur, _ = _executar(
            conn,
            """
            UPDATE inscricoes
            SET status = 'Confirmada', status_pagamento = %s
            WHERE id = %s
            """,
            (status_pagamento, inscricao_id),
        )
        conn.commit()
    finally:
        if cur is not None:
            cur.close()
        conn.close()


def excluir_inscricao(inscricao_id: int):
    conn = get_connection()
    cur = None
    try:
        cur, _ = _executar(
            conn,
            "DELETE FROM inscricoes WHERE id = %s",
            (inscricao_id,),
        )
        conn.commit()
    finally:
        if cur is not None:
            cur.close()
        conn.close()


def listar_inscritos_por_organizador(criador_id: int):
    conn = get_connection()
    cur = None
    try:
        cur, as_dict = _executar(
            conn,
            """
            SELECT id, titulo
            FROM atracoes
            WHERE criador_id = %s
            ORDER BY id DESC
            """,
            (criador_id,),
            dictionary=True,
        )
        eventos = _fetchall_dict(cur, as_dict)

        for evento in eventos:
            cur_ins, as_dict_ins = _executar(
                conn,
                """
                SELECT
                    i.id AS inscricao_id,
                    i.status,
                    i.status_pagamento,
                    i.codigo_comprovante,
                    u.id AS usuario_id,
                    u.nome,
                    u.nickname_geek,
                    u.email
                FROM inscricoes i
                JOIN usuarios u ON u.id = i.usuario_id
                WHERE i.atracao_id = %s
                ORDER BY i.id ASC
                """,
                (evento["id"],),
                dictionary=True,
            )
            evento["inscritos"] = _fetchall_dict(cur_ins, as_dict_ins)
            cur_ins.close()

        return eventos
    finally:
        if cur is not None:
            cur.close()
        conn.close()


def atualizar_status_pagamento(inscricao_id: int, status: str, status_pagamento: str):
    conn = get_connection()
    cur = None
    try:
        cur, _ = _executar(
            conn,
            """
            UPDATE inscricoes
            SET status = %s, status_pagamento = %s
            WHERE id = %s
            """,
            (status, status_pagamento, inscricao_id),
        )
        conn.commit()
    finally:
        if cur is not None:
            cur.close()
        conn.close()