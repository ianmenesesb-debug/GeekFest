import re
import unicodedata
from repositories import atracao_repo, usuario_repo


def _limpar_texto_pix(texto: str, limite: int, padrao: str) -> str:
    normalizado = unicodedata.normalize("NFKD", texto or "").encode("ASCII", "ignore").decode("ASCII")
    limpo = re.sub(r"[^A-Za-z0-9 ]", "", normalizado).strip().upper()
    return (limpo or padrao)[:limite]


def _eh_cpf_valido(digitos: str) -> bool:
    if len(digitos) != 11 or len(set(digitos)) == 1:
        return False
    soma1 = sum(int(digitos[i]) * (10 - i) for i in range(9))
    d1 = (soma1 * 10 % 11) % 10
    soma2 = sum(int(digitos[i]) * (11 - i) for i in range(10))
    d2 = (soma2 * 10 % 11) % 10
    return digitos[-2:] == f"{d1}{d2}"


def _normalizar_chave_pix(chave: str) -> str:
    chave = (chave or "").strip()
    if not chave:
        return ""

    # E-mail
    if "@" in chave:
        return chave.lower()

    # Chave aleatória (EVP - 36 caracteres com hífens)
    if len(chave) == 36 and chave.count("-") == 4:
        return chave.lower()

    # Telefone já com +55
    if chave.startswith("+"):
        return "+" + re.sub(r"\D", "", chave)

    digitos = re.sub(r"\D", "", chave)

    # Telefone informado com parênteses ou espaço, ex: (83) 99999-9999
    if "(" in chave or ")" in chave or " " in chave:
        return f"+55{digitos}" if not digitos.startswith("55") else f"+{digitos}"

    # CNPJ (14 dígitos)
    if len(digitos) == 14:
        return digitos

    # CPF explícito com ponto/traço (11 dígitos)
    if len(digitos) == 11 and ("." in chave or "-" in chave):
        return digitos

    # 11 dígitos sem pontuação: valida CPF primeiro antes de assumir celular
    if len(digitos) == 11:
        if _eh_cpf_valido(digitos):
            return digitos
        return f"+55{digitos}"

    # Telefone fixo com DDD (10 dígitos)
    if len(digitos) == 10:
        return f"+55{digitos}"

    return chave


def _tlv(campo_id: str, valor: str) -> str:
    return f"{campo_id}{len(valor):02d}{valor}"


def _calcular_crc16(payload: str) -> str:
    crc = 0xFFFF
    for byte in payload.encode("utf-8"):
        crc ^= byte << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = (crc << 1) ^ 0x1021
            else:
                crc <<= 1
            crc &= 0xFFFF
    return f"{crc:04X}"


def _montar_br_code_pix(chave_pix: str, valor: float, nome_recebedor: str, txid: str) -> str:
    chave_formatada = _normalizar_chave_pix(chave_pix)
    merchant_account = _tlv("00", "br.gov.bcb.pix") + _tlv("01", chave_formatada)
    additional_data = _tlv("05", txid)

    payload_sem_crc = (
        _tlv("00", "01")
        + _tlv("26", merchant_account)
        + _tlv("52", "0000")
        + _tlv("53", "986")
        + _tlv("54", f"{valor:.2f}")
        + _tlv("58", "BR")
        + _tlv("59", _limpar_texto_pix(nome_recebedor, 25, "EVENTO GEEK"))
        + _tlv("60", "BRASIL")
        + _tlv("62", additional_data)
        + "6304"
    )
    return payload_sem_crc + _calcular_crc16(payload_sem_crc)


def listar(categoria: str | None = None):
    return atracao_repo.listar_atracoes(categoria)


def criar(dados: dict):
    titulo = (dados.get("titulo") or "").strip()
    descricao = (dados.get("descricao") or "").strip()
    categoria = (dados.get("categoria") or "E-Sports").strip()
    local_sala = (dados.get("local_sala") or "").strip()
    horario = (dados.get("horario") or "").strip()
    criador_id = dados.get("criador_id")

    if not titulo or not criador_id:
        return None, "Título e criador_id são obrigatórios."

    if not usuario_repo.buscar_por_id(int(criador_id)):
        return None, "Usuário criador não encontrado."

    try:
        limite_vagas = int(dados.get("limite_vagas", 30))
        preco = float(str(dados.get("preco", 0.0)).replace(",", "."))
    except ValueError:
        return None, "Limite de vagas ou preço inválido."

    if limite_vagas < 1 or preco < 0:
        return None, "Limite de vagas deve ser maior que 0 e preço não pode ser negativo."

    chave_pix = _normalizar_chave_pix(dados.get("chave_pix") or "")
    if preco > 0 and not chave_pix:
        return None, "A chave PIX do organizador é obrigatória para atrações pagas."

    novo_id = atracao_repo.criar_atracao(
        {
            "titulo": titulo,
            "descricao": descricao,
            "categoria": categoria,
            "local_sala": local_sala,
            "horario": horario,
            "limite_vagas": limite_vagas,
            "preco": preco,
            "chave_pix": chave_pix if preco > 0 else None,
            "criador_id": int(criador_id),
        }
    )
    return atracao_repo.buscar_atracao_por_id(novo_id), None


def editar(atracao_id: int, dados: dict):
    atracao = atracao_repo.buscar_atracao_por_id(atracao_id)
    if not atracao:
        return None, "Atração não encontrada."

    usuario_id = dados.get("usuario_id")
    if usuario_id is None:
        return None, "usuario_id é obrigatório para editar a atração."

    if int(usuario_id) != atracao["criador_id"]:
        return None, "Apenas o criador da atração pode editá-la."

    try:
        limite_vagas = int(dados.get("limite_vagas", atracao["limite_vagas"]))
        preco = float(str(dados.get("preco", atracao["preco"])).replace(",", "."))
    except ValueError:
        return None, "Limite de vagas ou preço inválido."

    if limite_vagas < atracao["vagas_ocupadas"]:
        return None, "Limite de vagas não pode ser menor que o total de vagas já ocupadas."

    if preco < 0:
        return None, "Preço não pode ser negativo."

    if "chave_pix" in dados:
        chave_pix = _normalizar_chave_pix(dados.get("chave_pix") or "")
    else:
        chave_pix = _normalizar_chave_pix(atracao.get("chave_pix") or "")

    if preco > 0 and not chave_pix:
        return None, "A chave PIX do organizador é obrigatória para atrações pagas."

    atracao_repo.atualizar_atracao(
        atracao_id,
        {
            "titulo": (dados.get("titulo") or atracao["titulo"]).strip(),
            "descricao": (dados.get("descricao") if "descricao" in dados else atracao["descricao"]).strip(),
            "categoria": (dados.get("categoria") or atracao["categoria"]).strip(),
            "local_sala": (dados.get("local_sala") if "local_sala" in dados else atracao["local_sala"]).strip(),
            "horario": (dados.get("horario") if "horario" in dados else atracao["horario"]).strip(),
            "limite_vagas": limite_vagas,
            "preco": preco,
            "chave_pix": chave_pix if preco > 0 else None,
        },
    )
    return atracao_repo.buscar_atracao_por_id(atracao_id), None


def excluir(atracao_id: int, usuario_id: int | None = None):
    atracao = atracao_repo.buscar_atracao_por_id(atracao_id)
    if not atracao:
        return False, "Atração não encontrada."

    if usuario_id is None:
        return False, "usuario_id é obrigatório para excluir a atração."

    if int(usuario_id) != atracao["criador_id"]:
        return False, "Apenas o criador da atração pode excluí-la."

    atracao_repo.excluir_atracao(atracao_id)
    return True, "Atração excluída com sucesso."


def gerar_pix(atracao_id: int):
    atracao = atracao_repo.buscar_atracao_por_id(atracao_id)
    if not atracao:
        return None, "Atração não encontrada."

    preco = float(atracao.get("preco") or 0.0)
    if preco <= 0:
        return None, "Esta atração é gratuita e não requer pagamento via PIX."

    chave_pix = _normalizar_chave_pix(atracao.get("chave_pix") or "")
    if not chave_pix:
        return None, "O organizador não informou uma chave PIX para esta atração."

    criador = usuario_repo.buscar_por_id(int(atracao["criador_id"]))
    nome_recebedor = (criador.get("nome") if criador else None) or "EVENTO GEEK"
    txid = f"ATRACAO{atracao_id}"[:25]

    codigo_pix = _montar_br_code_pix(
        chave_pix=chave_pix,
        valor=preco,
        nome_recebedor=nome_recebedor,
        txid=txid,
    )

    return {
        "atracao_id": atracao["id"],
        "titulo": atracao["titulo"],
        "valor": preco,
        "chave_pix": chave_pix,
        "codigo_pix": codigo_pix,
    }, None