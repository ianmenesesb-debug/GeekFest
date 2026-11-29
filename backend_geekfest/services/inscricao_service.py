import random
from repositories import atracao_repo, inscricao_repo, usuario_repo
from services.email_service import (
    enviar_comprovante_com_qrcode,
    enviar_confirmacao_reembolso,
    enviar_notificacao_organizador_inscricao,
    enviar_status_fila,
)


def _gerar_codigo_comprovante():
    return f"GF-2026-{random.randint(1000, 9999)}"


def _calcular_posicao_fila(atracao_id: int, inscricao_id: int) -> int:
    fila = (
        inscricao_repo.listar_por_atracao_e_status(atracao_id, "Fila de Espera")
        or []
    )
    for idx, item in enumerate(fila, start=1):
        if int(item.get("id", 0)) == int(inscricao_id):
            return idx
    return len(fila) if fila else 1


def _notificar_comprovante(
    usuario: dict, atracao: dict, codigo: str, preco: float
):
    valor_txt = f"R$ {preco:.2f} (via PIX)" if preco > 0.0 else "Gratuito"
    ok_email, msg_email = enviar_comprovante_com_qrcode(
        destinatario=usuario["email"],
        nome=usuario["nome"],
        codigo_comprovante=codigo,
        atracao_titulo=atracao["titulo"],
        local_sala=atracao.get("local_sala", ""),
        horario=atracao.get("horario", ""),
        valor_pago=valor_txt,
    )
    if not ok_email:
        print(f"[AVISO COMPROVANTE] {msg_email}")


def _notificar_organizador(
    atracao: dict,
    participante: dict,
    codigo: str,
    status_inscricao: str,
):
    email_org = (
        atracao.get("organizador_email") or atracao.get("email_organizador") or ""
    ).strip()
    nome_org = (
        atracao.get("organizador_nome") or atracao.get("nome_organizador") or ""
    ).strip()

    if not email_org:
        org_id = (
            atracao.get("criador_id")
            or atracao.get("organizador_id")
            or atracao.get("criado_por")
            or atracao.get("usuario_id")
        )
        if org_id:
            org = usuario_repo.buscar_por_id(int(org_id))
            if org:
                email_org = (org.get("email") or "").strip()
                nome_org = nome_org or (org.get("nome") or "")

    if not email_org:
        return

    ok_email, msg_email = enviar_notificacao_organizador_inscricao(
        email_organizador=email_org,
        nome_organizador=nome_org or "Organizador",
        participante_nome=participante["nome"],
        participante_nickname=participante.get("nickname_geek", ""),
        participante_email=participante["email"],
        atracao_titulo=atracao["titulo"],
        codigo_comprovante=codigo,
        status_inscricao=status_inscricao,
    )
    if not ok_email:
        print(f"[AVISO ORGANIZADOR] {msg_email}")


def _promover_proximo_da_fila(atracao: dict, vagas_atuais: int):
    fila = inscricao_repo.listar_por_atracao_e_status(
        atracao["id"], "Fila de Espera"
    )
    if fila and vagas_atuais < int(atracao["limite_vagas"]):
        primeiro = fila[0]
        eh_gratuito = float(atracao["preco"]) <= 0.0
        status_pag = (
            "Gratuito" if eh_gratuito else "Pendente (Aguardando Organizador)"
        )
        inscricao_repo.promover_inscricao(primeiro["id"], status_pag)
        if not eh_gratuito:
            inscricao_repo.atualizar_status_pagamento(
                primeiro["id"],
                "Aguardando Confirmação",
                "Pendente (Aguardando Organizador)",
            )
        atracao_repo.atualizar_vagas_ocupadas(atracao["id"], vagas_atuais + 1)

        promovido = inscricao_repo.buscar_inscricao_por_id(primeiro["id"]) or primeiro
        usuario_promovido = usuario_repo.buscar_por_id(int(promovido["usuario_id"]))
        if usuario_promovido and eh_gratuito:
            _notificar_comprovante(
                usuario_promovido,
                atracao,
                promovido.get("codigo_comprovante") or _gerar_codigo_comprovante(),
                float(atracao["preco"]),
            )


def inscrever_usuario(dados: dict):
    usuario_id = dados.get("usuario_id")
    atracao_id = dados.get("atracao_id")
    pagamento_aprovado = bool(dados.get("pagamento_aprovado", False))
    metodo_pagamento = (dados.get("metodo_pagamento") or "PIX").strip().upper()

    if not usuario_id or not atracao_id:
        return None, "usuario_id e atracao_id são obrigatórios."

    usuario = usuario_repo.buscar_por_id(int(usuario_id))
    if not usuario:
        return None, "Usuário não encontrado."

    atracao = atracao_repo.buscar_atracao_por_id(int(atracao_id))
    if not atracao:
        return None, "Atração não encontrada."

    existente = inscricao_repo.buscar_inscricao_usuario_atracao(
        int(usuario_id), int(atracao_id)
    )
    if existente:
        return (
            None,
            "Você já possui inscrição ou está na fila de espera desta atração.",
        )

    preco = float(atracao["preco"])
    eh_gratuito = preco <= 0.0
    esta_lotada = int(atracao["vagas_ocupadas"]) >= int(atracao["limite_vagas"])
    codigo = _gerar_codigo_comprovante()

    if not eh_gratuito:
        if metodo_pagamento != "PIX":
            return None, "Forma de pagamento inválida. Apenas PIX é aceito."
        if not (atracao.get("chave_pix") or "").strip():
            return None, "Esta atração paga não possui chave PIX cadastrada pelo organizador."

    if esta_lotada:
        novo_id = inscricao_repo.criar_inscricao({
            "codigo_comprovante": codigo,
            "atracao_id": int(atracao_id),
            "usuario_id": int(usuario_id),
            "status": "Fila de Espera",
            "status_pagamento": "Gratuito" if eh_gratuito else "Aguardando Vaga",
            "valor_pago": preco,
        })
        inscricao = inscricao_repo.buscar_inscricao_usuario_atracao(
            int(usuario_id), int(atracao_id)
        )
        posicao = _calcular_posicao_fila(int(atracao_id), int(novo_id))

        ok_email, msg_email = enviar_status_fila(
            destinatario=usuario["email"],
            nome=usuario["nome"],
            atracao_titulo=atracao["titulo"],
            posicao=posicao,
        )
        if not ok_email:
            print(f"[AVISO FILA] {msg_email}")

        _notificar_organizador(atracao, usuario, codigo, "Fila de Espera")

        return {
            "id": novo_id,
            "inscricao": inscricao,
            "posicao_fila": posicao,
            "mensagem": (
                f"Atração lotada: você entrou na fila de espera na posição #{posicao}."
            ),
        }, None

    if not eh_gratuito and not pagamento_aprovado:
        return None, "Informe a realização do pagamento via PIX."

    # Gratuito confirma na hora; Pago fica bloqueado aguardando o organizador conferir o PIX
    status_inicial = "Confirmada" if eh_gratuito else "Aguardando Confirmação"
    status_pagamento = (
        "Gratuito" if eh_gratuito else "Pendente (Aguardando Organizador)"
    )

    novo_id = inscricao_repo.criar_inscricao({
        "codigo_comprovante": codigo,
        "atracao_id": int(atracao_id),
        "usuario_id": int(usuario_id),
        "status": status_inicial,
        "status_pagamento": status_pagamento,
        "valor_pago": preco,
    })
    atracao_repo.atualizar_vagas_ocupadas(
        int(atracao_id), int(atracao["vagas_ocupadas"]) + 1
    )
    inscricao = inscricao_repo.buscar_inscricao_usuario_atracao(
        int(usuario_id), int(atracao_id)
    )

    if eh_gratuito:
        _notificar_comprovante(usuario, atracao, codigo, preco)
        _notificar_organizador(atracao, usuario, codigo, "Confirmada")
        mensagem_sucesso = "Obrigado pela inscrição!"
    else:
        _notificar_organizador(
            atracao, usuario, codigo, "Aguardando Confirmação de PIX"
        )
        mensagem_sucesso = (
            "PIX informado! Aguardando o organizador confirmar o recebimento para liberar seu ingresso."
        )

    return {
        "id": novo_id,
        "inscricao": inscricao,
        "mensagem": mensagem_sucesso,
    }, None


def confirmar_pagamento(inscricao_id: int, criador_id: int | None = None):
    inscricao = inscricao_repo.buscar_inscricao_por_id(int(inscricao_id))
    if not inscricao:
        return None, "Inscrição não encontrada."

    if inscricao.get("status") == "Confirmada":
        return None, "Este pagamento já foi confirmado."

    if inscricao.get("status") != "Aguardando Confirmação":
        return None, "Esta inscrição não está aguardando confirmação de pagamento."

    atracao = atracao_repo.buscar_atracao_por_id(int(inscricao["atracao_id"]))
    if not atracao:
        return None, "Atração não encontrada."

    if criador_id is not None and int(criador_id) != int(atracao["criador_id"]):
        return None, "Apenas o organizador desta atração pode confirmar o pagamento."

    inscricao_repo.atualizar_status_pagamento(
        int(inscricao_id), "Confirmada", "Aprovado (Pago)"
    )

    atualizada = inscricao_repo.buscar_inscricao_por_id(int(inscricao_id))
    usuario = usuario_repo.buscar_por_id(int(inscricao["usuario_id"]))
    if usuario and atualizada:
        _notificar_comprovante(
            usuario,
            atracao,
            atualizada.get("codigo_comprovante") or _gerar_codigo_comprovante(),
            float(atracao["preco"]),
        )

    return {
        "inscricao": atualizada,
        "mensagem": "Pagamento PIX confirmado e ingresso enviado ao participante!",
    }, None


def recusar_pagamento(inscricao_id: int, criador_id: int | None = None):
    inscricao = inscricao_repo.buscar_inscricao_por_id(int(inscricao_id))
    if not inscricao:
        return False, "Inscrição não encontrada."

    if inscricao.get("status") != "Aguardando Confirmação":
        return False, "Apenas inscrições aguardando confirmação podem ser recusadas."

    atracao = atracao_repo.buscar_atracao_por_id(int(inscricao["atracao_id"]))
    if not atracao:
        return False, "Atração não encontrada."

    if criador_id is not None and int(criador_id) != int(atracao["criador_id"]):
        return False, "Apenas o organizador desta atração pode recusar o pagamento."

    inscricao_repo.excluir_inscricao(int(inscricao_id))
    vagas_atuais = max(0, int(atracao["vagas_ocupadas"]) - 1)
    atracao_repo.atualizar_vagas_ocupadas(atracao["id"], vagas_atuais)
    _promover_proximo_da_fila(atracao, vagas_atuais)

    return True, "Pagamento recusado e vaga liberada."


def solicitar_reembolso(inscricao_id: int):
    inscricao = inscricao_repo.buscar_inscricao_por_id(int(inscricao_id))
    if not inscricao:
        return None, "Inscrição não encontrada."

    if inscricao.get("status") == "Fila de Espera":
        return None, "Você está na fila de espera. Use a opção de sair da fila."

    atracao = atracao_repo.buscar_atracao_por_id(int(inscricao["atracao_id"]))
    usuario = usuario_repo.buscar_por_id(int(inscricao["usuario_id"]))
    valor_pago = float(
        inscricao.get("valor_pago") or (atracao.get("preco") if atracao else 0.0)
    )
    codigo = inscricao.get("codigo_comprovante") or _gerar_codigo_comprovante()
    status_anterior = inscricao.get("status")

    if hasattr(inscricao_repo, "marcar_reembolso"):
        inscricao_repo.marcar_reembolso(int(inscricao_id))
    else:
        inscricao_repo.excluir_inscricao(int(inscricao_id))

    if atracao and status_anterior in ("Confirmada", "Aguardando Confirmação"):
        vagas_atuais = max(0, int(atracao["vagas_ocupadas"]) - 1)
        atracao_repo.atualizar_vagas_ocupadas(atracao["id"], vagas_atuais)
        _promover_proximo_da_fila(atracao, vagas_atuais)

    if usuario and status_anterior == "Confirmada":
        ok_email, msg_email = enviar_confirmacao_reembolso(
            destinatario=usuario["email"],
            nome=usuario["nome"],
            atracao_titulo=atracao["titulo"] if atracao else "Evento GeekFest",
            codigo_comprovante=codigo,
            valor_reembolsado=valor_pago,
        )
        if not ok_email:
            print(f"[AVISO REEMBOLSO] {msg_email}")

    return {
        "inscricao_id": int(inscricao_id),
        "valor_reembolsado": valor_pago,
        "mensagem": "Inscrição cancelada/reembolsada com sucesso!",
    }, None


def sair_da_fila(inscricao_id: int):
    inscricao = inscricao_repo.buscar_inscricao_por_id(int(inscricao_id))
    if not inscricao:
        return False, "Registro de fila não encontrado."

    if inscricao.get("status") != "Fila de Espera":
        return False, "A inscrição não está na fila de espera."

    inscricao_repo.excluir_inscricao(int(inscricao_id))
    return True, "Você saiu da fila de espera."


def cancelar_inscricao(inscricao_id: int):
    inscricao = inscricao_repo.buscar_inscricao_por_id(inscricao_id)
    if not inscricao:
        return False, "Inscrição não encontrada."

    atracao = atracao_repo.buscar_atracao_por_id(inscricao["atracao_id"])
    status_anterior = inscricao.get("status")
    inscricao_repo.excluir_inscricao(inscricao_id)

    if atracao and status_anterior in ("Confirmada", "Aguardando Confirmação"):
        vagas_atuais = max(0, int(atracao["vagas_ocupadas"]) - 1)
        atracao_repo.atualizar_vagas_ocupadas(atracao["id"], vagas_atuais)
        _promover_proximo_da_fila(atracao, vagas_atuais)

    return True, "Inscrição cancelada com sucesso."


def promover_da_fila(inscricao_id: int):
    inscricao = inscricao_repo.buscar_inscricao_por_id(inscricao_id)
    if not inscricao:
        return None, "Registro de fila não encontrado."

    if inscricao["status"] != "Fila de Espera":
        return None, "Participante já está confirmado."

    atracao = atracao_repo.buscar_atracao_por_id(inscricao["atracao_id"])
    if not atracao:
        return None, "Atração não encontrada."

    if int(atracao["vagas_ocupadas"]) >= int(atracao["limite_vagas"]):
        return None, "Não há vagas disponíveis no momento."

    status_pag = (
        "Gratuito" if float(atracao["preco"]) <= 0.0 else "Aprovado (Pago)"
    )
    inscricao_repo.promover_inscricao(inscricao_id, status_pag)
    atracao_repo.atualizar_vagas_ocupadas(
        atracao["id"], int(atracao["vagas_ocupadas"]) + 1
    )

    atualizada = inscricao_repo.buscar_inscricao_usuario_atracao(
        inscricao["usuario_id"], inscricao["atracao_id"]
    )
    usuario = usuario_repo.buscar_por_id(int(inscricao["usuario_id"]))
    if usuario and atualizada:
        _notificar_comprovante(
            usuario,
            atracao,
            atualizada.get("codigo_comprovante")
            or inscricao.get("codigo_comprovante")
            or _gerar_codigo_comprovante(),
            float(atracao["preco"]),
        )

    return atualizada, None


def obter_participantes_e_fila(atracao_id: int):
    atracao = atracao_repo.buscar_atracao_por_id(atracao_id)
    if not atracao:
        return None, "Atração não encontrada."

    confirmados = inscricao_repo.listar_por_atracao_e_status(
        atracao_id, "Confirmada"
    )
    pendentes = inscricao_repo.listar_por_atracao_e_status(
        atracao_id, "Aguardando Confirmação"
    )
    fila = inscricao_repo.listar_por_atracao_e_status(
        atracao_id, "Fila de Espera"
    )

    linhas = [
        "LISTA DE CONVIDADOS - GEEKFEST 2026",
        f"Atração: {atracao['titulo']}",
        f"Local: {atracao['local_sala']} | Horário: {atracao['horario']}",
        f"Inscritos Confirmados: {len(confirmados)}/{atracao['limite_vagas']}",
        "----------------------------------------",
    ]
    if not confirmados:
        linhas.append("Nenhum participante confirmado.")
    else:
        for idx, p in enumerate(confirmados, start=1):
            linhas.append(
                f"{idx}. {p['participante_nome']} (@{p['participante_nickname']}) -"
                f" {p['codigo_comprovante']}"
            )

    return {
        "confirmados": confirmados,
        "aguardando_confirmacao": pendentes,
        "fila_de_espera": fila,
        "lista_convidados_texto": "\n".join(linhas),
    }, None