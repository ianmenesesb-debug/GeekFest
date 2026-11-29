from flask import Blueprint, request, jsonify
from services import auth_service

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.post("/cadastro")
def cadastro():
  dados = request.get_json(silent=True) or {}
  resultado, erro = auth_service.cadastrar_usuario(dados)
  if erro:
    return jsonify({"erro": erro}), 400
  return jsonify(resultado), 201


@auth_bp.post("/login")
def login():
  dados = request.get_json(silent=True) or {}
  resultado, erro = auth_service.autenticar_usuario(dados)
  if erro:
    return jsonify({"erro": erro}), 401
  return jsonify(resultado), 200


@auth_bp.post("/recuperar-senha")
def recuperar_senha():
  dados = request.get_json(silent=True) or {}
  resultado, erro = auth_service.solicitar_recuperacao_senha(
      dados.get("email", "")
  )
  if erro:
    return jsonify({"erro": erro}), 404
  return jsonify(resultado), 200


@auth_bp.post("/redefinir-senha")
def redefinir_senha():
  dados = request.get_json(silent=True) or {}
  resultado, erro = auth_service.redefinir_senha(dados)
  if erro:
    return jsonify({"erro": erro}), 400
  return jsonify(resultado), 200


@auth_bp.post("/logout")
def logout():
  return jsonify({"mensagem": "Sessão encerrada com sucesso."}), 200


@auth_bp.get("/redefinir-senha-pagina")
def redefinir_senha_pagina():
  token = request.args.get("token", "")
  return (
      f"""
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
      <meta charset="UTF-8" />
      <title>Redefinir Senha — GeekFest</title>
      <style>
        body {{ font-family: Arial, sans-serif; max-width: 420px; margin: 50px auto; padding: 20px; }}
        input, button {{ width: 100%; padding: 10px; margin-top: 10px; box-sizing: border-box; }}
        button {{ background: #6c2bd9; color: #fff; border: none; border-radius: 6px; cursor: pointer; }}
        #msg {{ margin-top: 14px; font-weight: bold; }}
      </style>
    </head>
    <body>
      <h2>Redefinir Senha — GeekFest</h2>
      <form id="formReset">
        <input type="hidden" id="token" value="{token}" />
        <label>Nova senha (mín. 6 caracteres):</label>
        <input type="password" id="nova_senha" required minlength="6" />
        <button type="submit">Salvar nova senha</button>
      </form>
      <div id="msg"></div>
      <script>
        document.getElementById("formReset").addEventListener("submit", async (e) => {{
          e.preventDefault();
          const token = document.getElementById("token").value;
          const nova_senha = document.getElementById("nova_senha").value;
          const resp = await fetch("/auth/redefinir-senha", {{
            method: "POST",
            headers: {{ "Content-Type": "application/json" }},
            body: JSON.stringify({{ token, nova_senha }})
          }});
          const data = await resp.json();
          document.getElementById("msg").innerText = data.mensagem || data.erro || "Concluído.";
        }});
      </script>
    </body>
    </html>
    """,
      200,
  )


@auth_bp.route("/conta/<int:usuario_id>", methods=["DELETE", "POST"])
def excluir_conta_rota(usuario_id: int):
  ok, mensagem = auth_service.excluir_conta(usuario_id)
  if not ok:
    return jsonify({"erro": mensagem}), 404
  return jsonify({"mensagem": mensagem}), 200