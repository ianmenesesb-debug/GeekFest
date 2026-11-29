from database.connection import get_connection


def buscar_inscricao_usuario_atracao(usuario_id: int, atracao_id: int):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT i.*, a.titulo AS atracao_titulo, a.local_sala, a.horario,
                   u.nome AS participante_nome, u.nickname_geek AS participante_nickname, u.email AS participante_email
            FROM inscricoes i
            JOIN atracoes a ON a.id = i.atracao_id
            JOIN usuarios u ON u.id = i.usuario_id
            WHERE i.usuario_id = %s AND i.atracao_id = %s
            """,
            (usuario_id, atracao_id),
        )
        return cursor.fetchone()
    finally:
        cursor.close()
        conn.close()


def listar_inscricoes_usuario(usuario_id: int):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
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
        )
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()


def listar_por_atracao_e_status(atracao_id: int, status: str):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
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
        )
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()


def buscar_inscricao_por_id(inscricao_id: int):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM inscricoes WHERE id = %s", (inscricao_id,))
        return cursor.fetchone()
    finally:
        cursor.close()
        conn.close()


def criar_inscricao(dados: dict):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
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
        return cursor.lastrowid
    finally:
        cursor.close()
        conn.close()


def promover_inscricao(inscricao_id: int, status_pagamento: str):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            UPDATE inscricoes
            SET status = 'Confirmada', status_pagamento = %s
            WHERE id = %s
            """,
            (status_pagamento, inscricao_id),
        )
        conn.commit()
    finally:
        cursor.close()
        conn.close()


def excluir_inscricao(inscricao_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM inscricoes WHERE id = %s", (inscricao_id,))
        conn.commit()
    finally:
        cursor.close()
        conn.close()


def listar_inscritos_por_organizador(criador_id: int):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT id, titulo
            FROM atracoes
            WHERE criador_id = %s
            ORDER BY id DESC
            """,
            (criador_id,),
        )
        eventos = cursor.fetchall()

        for evento in eventos:
            cursor.execute(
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
            )
            evento["inscritos"] = cursor.fetchall()

        return eventos
    finally:
        cursor.close()
        conn.close()
        
def atualizar_status_pagamento(inscricao_id: int, status: str, status_pagamento: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        UPDATE inscricoes
        SET status = %s, status_pagamento = %s
        WHERE id = %s
        """,
        (status, status_pagamento, inscricao_id),
    )
    conn.commit()
    cursor.close()
    conn.close()