from flask import Blueprint, request, jsonify
from services import atracao_service

atracao_bp = Blueprint("atracoes", __name__, url_prefix="/atracoes")


@atracao_bp.get("")
def listar_atracoes():
    categoria = request.args.get("categoria")
    atracoes = atracao_service.listar(categoria)
    return jsonify({"atracoes": atracoes}), 200


@atracao_bp.post("")
def criar_atracao():
    dados = request.get_json(silent=True) or {}
    atracao, erro = atracao_service.criar(dados)
    if erro:
        return jsonify({"erro": erro}), 400
    return jsonify({"atracao": atracao, "mensagem": "Atração cadastrada com sucesso."}), 201


@atracao_bp.put("/<int:atracao_id>")
def editar_atracao(atracao_id: int):
    dados = request.get_json(silent=True) or {}
    atracao, erro = atracao_service.editar(atracao_id, dados)
    if erro:
        return jsonify({"erro": erro}), 400
    return jsonify({"atracao": atracao, "mensagem": "Atração atualizada com sucesso."}), 200


@atracao_bp.delete("/<int:atracao_id>")
def excluir_atracao(atracao_id: int):
    dados = request.get_json(silent=True) or {}
    usuario_id = request.args.get("usuario_id", type=int) or dados.get("usuario_id")
    ok, mensagem = atracao_service.excluir(atracao_id, usuario_id)
    if not ok:
        return jsonify({"erro": mensagem}), 400
    return jsonify({"mensagem": mensagem}), 200


@atracao_bp.get("/<int:atracao_id>/pix")
def gerar_pix_atracao(atracao_id: int):
    dados_pix, erro = atracao_service.gerar_pix(atracao_id)
    if erro:
        return jsonify({"erro": erro}), 400
    return jsonify(dados_pix), 200