from database.connection import get_connection


def buscar_por_email(email: str):
  conn = get_connection()
  cursor = conn.cursor(dictionary=True)
  try:
    cursor.execute("SELECT * FROM usuarios WHERE email = %s", (email,))
    return cursor.fetchone()
  finally:
    cursor.close()
    conn.close()


def buscar_por_id(usuario_id: int):
  conn = get_connection()
  cursor = conn.cursor(dictionary=True)
  try:
    cursor.execute(
        "SELECT id, nome, nickname_geek, email FROM usuarios WHERE id = %s",
        (usuario_id,),
    )
    return cursor.fetchone()
  finally:
    cursor.close()
    conn.close()


def criar_usuario(nome: str, nickname_geek: str, email: str, senha_hash: str):
  conn = get_connection()
  cursor = conn.cursor()
  try:
    cursor.execute(
        """
            INSERT INTO usuarios (nome, nickname_geek, email, senha_hash)
            VALUES (%s, %s, %s, %s)
            """,
        (nome, nickname_geek, email, senha_hash),
    )
    conn.commit()
    return cursor.lastrowid
  finally:
    cursor.close()
    conn.close()


def salvar_codigo_recuperacao(email: str, codigo: str):
  conn = get_connection()
  cursor = conn.cursor()
  try:
    cursor.execute(
        "UPDATE usuarios SET codigo_recuperacao = %s WHERE email = %s",
        (codigo, email),
    )
    conn.commit()
    return cursor.rowcount > 0
  finally:
    cursor.close()
    conn.close()


def atualizar_senha_por_email(email: str, nova_senha_hash: str):
  conn = get_connection()
  cursor = conn.cursor()
  try:
    cursor.execute(
        """
            UPDATE usuarios
            SET senha_hash = %s, codigo_recuperacao = NULL
            WHERE email = %s
            """,
        (nova_senha_hash, email),
    )
    conn.commit()
    return cursor.rowcount > 0
  finally:
    cursor.close()
    conn.close()


def redefinir_senha_por_codigo(email: str, codigo: str, nova_senha_hash: str):
  conn = get_connection()
  cursor = conn.cursor()
  try:
    cursor.execute(
        """
            UPDATE usuarios
            SET senha_hash = %s, codigo_recuperacao = NULL
            WHERE email = %s AND codigo_recuperacao = %s
            """,
        (nova_senha_hash, email, codigo),
    )
    conn.commit()
    return cursor.rowcount > 0
  finally:
    cursor.close()
    conn.close()


def excluir_usuario(usuario_id: int):
  conn = get_connection()
  cursor = conn.cursor()
  try:
    cursor.execute("DELETE FROM inscricoes WHERE usuario_id = %s", (usuario_id,))
    try:
      cursor.execute(
          "UPDATE atracoes SET criador_id = NULL WHERE criador_id = %s",
          (usuario_id,),
      )
    except Exception:
      cursor.execute(
          """
                DELETE FROM inscricoes
                WHERE atracao_id IN (SELECT id FROM atracoes WHERE criador_id = %s)
                """,
          (usuario_id,),
      )
      cursor.execute("DELETE FROM atracoes WHERE criador_id = %s", (usuario_id,))

    cursor.execute("DELETE FROM usuarios WHERE id = %s", (usuario_id,))
    conn.commit()
    return cursor.rowcount > 0
  finally:
    cursor.close()
    conn.close()