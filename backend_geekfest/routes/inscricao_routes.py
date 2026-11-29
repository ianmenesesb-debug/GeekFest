from flask import Blueprint, request, jsonify
from services import inscricao_service

inscricao_bp = Blueprint("inscricoes", __name__)


@inscricao_bp.post("/inscricoes")
def inscrever():
  dados = request.get_json(silent=True) or {}
  resultado, erro = inscricao_service.inscrever_usuario(dados)
  if erro:
    return jsonify({"erro": erro}), 400
  return jsonify(resultado), 201


@inscricao_bp.get("/inscricoes/usuario/<int:usuario_id>")
def inscricoes_usuario(usuario_id: int):
  inscricoes = inscricao_service.inscricao_repo.listar_inscricoes_usuario(
      usuario_id
  )
  return jsonify({"inscricoes": inscricoes}), 200


@inscricao_bp.delete("/inscricoes/<int:inscricao_id>")
def cancelar(inscricao_id: int):
  ok, mensagem = inscricao_service.cancelar_inscricao(inscricao_id)
  if not ok:
    return jsonify({"erro": mensagem}), 404
  return jsonify({"mensagem": mensagem}), 200


@inscricao_bp.get("/atracoes/<int:atracao_id>/participantes")
def participantes_atracao(atracao_id: int):
  resultado, erro = inscricao_service.obter_participantes_e_fila(atracao_id)
  if erro:
    return jsonify({"erro": erro}), 404
  return jsonify(resultado), 200


@inscricao_bp.post("/inscricoes/<int:inscricao_id>/promover")
def promover(inscricao_id: int):
  inscricao, erro = inscricao_service.promover_da_fila(inscricao_id)
  if erro:
    return jsonify({"erro": erro}), 400
  return (
      jsonify({
          "inscricao": inscricao,
          "mensagem": "Participante promovido para vaga confirmada.",
      }),
      200,
  )


@inscricao_bp.post("/inscricoes/<int:inscricao_id>/reembolso")
def reembolsar(inscricao_id: int):
  resultado, erro = inscricao_service.solicitar_reembolso(inscricao_id)
  if erro:
    return jsonify({"erro": erro}), 400
  return jsonify(resultado), 200


@inscricao_bp.post("/inscricoes/<int:inscricao_id>/sair-fila")
def sair_da_fila_rota(inscricao_id: int):
  ok, mensagem = inscricao_service.sair_da_fila(inscricao_id)
  if not ok:
    return jsonify({"erro": mensagem}), 400
  return jsonify({"mensagem": mensagem}), 200

@inscricao_bp.get("/organizador/<int:criador_id>/inscricoes")
def inscritos_do_organizador(criador_id: int):
  eventos = inscricao_service.inscricao_repo.listar_inscritos_por_organizador(
      criador_id
  )
  return jsonify({"eventos": eventos}), 200

@inscricao_bp.post("/inscricoes/<int:inscricao_id>/confirmar-pagamento")
def confirmar_pagamento_rota(inscricao_id: int):
    dados = request.get_json(silent=True) or {}
    criador_id = dados.get("criador_id")
    resultado, erro = inscricao_service.confirmar_pagamento(
        inscricao_id, criador_id=criador_id
    )
    if erro:
        return jsonify({"erro": erro}), 400
    return jsonify(resultado), 200


@inscricao_bp.post("/inscricoes/<int:inscricao_id>/recusar-pagamento")
def recusar_pagamento_rota(inscricao_id: int):
    dados = request.get_json(silent=True) or {}
    criador_id = dados.get("criador_id")
    ok, mensagem = inscricao_service.recusar_pagamento(
        inscricao_id, criador_id=criador_id
    )
    if not ok:
        return jsonify({"erro": mensagem}), 400
    return jsonify({"mensagem": mensagem}), 200