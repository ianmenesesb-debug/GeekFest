from database.connection import get_connection


def listar_atracoes(categoria: str | None = None):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        if categoria and categoria != "Todas":
            cursor.execute(
                "SELECT * FROM atracoes WHERE categoria = %s ORDER BY id DESC",
                (categoria,),
            )
        else:
            cursor.execute("SELECT * FROM atracoes ORDER BY id DESC")
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()


def buscar_atracao_por_id(atracao_id: int):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM atracoes WHERE id = %s", (atracao_id,))
        return cursor.fetchone()
    finally:
        cursor.close()
        conn.close()


def criar_atracao(dados: dict):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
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
        return cursor.lastrowid
    finally:
        cursor.close()
        conn.close()


def atualizar_atracao(atracao_id: int, dados: dict):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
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
        return cursor.rowcount > 0
    finally:
        cursor.close()
        conn.close()


def excluir_atracao(atracao_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM atracoes WHERE id = %s", (atracao_id,))
        conn.commit()
        return cursor.rowcount > 0
    finally:
        cursor.close()
        conn.close()


def atualizar_vagas_ocupadas(atracao_id: int, novas_vagas: int):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "UPDATE atracoes SET vagas_ocupadas = %s WHERE id = %s",
            (max(0, novas_vagas), atracao_id),
        )
        conn.commit()
    finally:
        cursor.close()
        conn.close()