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


def buscar_por_email(email: str):
  conn = get_connection()
  cur = None
  try:
    cur, as_dict = _executar(
        conn,
        "SELECT * FROM usuarios WHERE email = %s",
        (email,),
        dictionary=True,
    )
    return _fetchone_dict(cur, as_dict)
  finally:
    if cur is not None:
      cur.close()
    conn.close()


def buscar_por_id(usuario_id: int):
  conn = get_connection()
  cur = None
  try:
    cur, as_dict = _executar(
        conn,
        "SELECT id, nome, nickname_geek, email FROM usuarios WHERE id = %s",
        (usuario_id,),
        dictionary=True,
    )
    return _fetchone_dict(cur, as_dict)
  finally:
    if cur is not None:
      cur.close()
    conn.close()


def criar_usuario(nome: str, nickname_geek: str, email: str, senha_hash: str):
  conn = get_connection()
  cur = None
  try:
    cur, _ = _executar(
        conn,
        """
            INSERT INTO usuarios (nome, nickname_geek, email, senha_hash)
            VALUES (%s, %s, %s, %s)
            """,
        (nome, nickname_geek, email, senha_hash),
    )
    conn.commit()
    return cur.lastrowid
  finally:
    if cur is not None:
      cur.close()
    conn.close()


def salvar_codigo_recuperacao(email: str, codigo: str):
  conn = get_connection()
  cur = None
  try:
    cur, _ = _executar(
        conn,
        "UPDATE usuarios SET codigo_recuperacao = %s WHERE email = %s",
        (codigo, email),
    )
    conn.commit()
    return cur.rowcount > 0
  finally:
    if cur is not None:
      cur.close()
    conn.close()


def atualizar_senha_por_email(email: str, nova_senha_hash: str):
  conn = get_connection()
  cur = None
  try:
    cur, _ = _executar(
        conn,
        """
            UPDATE usuarios
            SET senha_hash = %s, codigo_recuperacao = NULL
            WHERE email = %s
            """,
        (nova_senha_hash, email),
    )
    conn.commit()
    return cur.rowcount > 0
  finally:
    if cur is not None:
      cur.close()
    conn.close()


def redefinir_senha_por_codigo(email: str, codigo: str, nova_senha_hash: str):
  conn = get_connection()
  cur = None
  try:
    cur, _ = _executar(
        conn,
        """
            UPDATE usuarios
            SET senha_hash = %s, codigo_recuperacao = NULL
            WHERE email = %s AND codigo_recuperacao = %s
            """,
        (nova_senha_hash, email, codigo),
    )
    conn.commit()
    return cur.rowcount > 0
  finally:
    if cur is not None:
      cur.close()
    conn.close()


def excluir_usuario(usuario_id: int):
  conn = get_connection()
  cur = None
  try:
    cur, _ = _executar(
        conn, "DELETE FROM inscricoes WHERE usuario_id = %s", (usuario_id,)
    )
    try:
      _executar(
          conn,
          "UPDATE atracoes SET criador_id = NULL WHERE criador_id = %s",
          (usuario_id,),
      )
    except Exception:
      _executar(
          conn,
          """
                DELETE FROM inscricoes
                WHERE atracao_id IN (SELECT id FROM atracoes WHERE criador_id = %s)
                """,
          (usuario_id,),
      )
      _executar(
          conn, "DELETE FROM atracoes WHERE criador_id = %s", (usuario_id,)
      )

    _executar(conn, "DELETE FROM usuarios WHERE id = %s", (usuario_id,))
    conn.commit()
    return cur.rowcount > 0
  finally:
    if cur is not None:
      cur.close()
    conn.close()