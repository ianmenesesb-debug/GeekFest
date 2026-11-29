from email.message import EmailMessage
from io import BytesIO
import re
import smtplib
from config import Config
import dns.resolver
import qrcode

_EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def validar_email_existente(email: str) -> tuple[bool, str]:
  email_limpo = (email or "").strip().lower()

  if not _EMAIL_REGEX.match(email_limpo):
    return False, "E-mail inválido"

  dominio = email_limpo.split("@", 1)[1]

  try:
    respostas = dns.resolver.resolve(dominio, "MX")
    if not respostas:
      return False, "E-mail inválido"
  except Exception:
    return False, "E-mail inválido"

  return True, ""


def _gerar_qrcode_png_bytes(conteudo: str) -> bytes:
  qr = qrcode.QRCode(
      version=1,
      error_correction=qrcode.constants.ERROR_CORRECT_M,
      box_size=8,
      border=2,
  )
  qr.add_data(conteudo)
  qr.make(fit=True)
  img = qr.make_image(fill_color="black", back_color="white")
  buffer = BytesIO()
  img.save(buffer, format="PNG")
  return buffer.getvalue()


def _enviar_email(
    destinatario: str,
    assunto: str,
    corpo_texto: str,
    corpo_html: str | None = None,
    qr_png_bytes: bytes | None = None,
    qr_cid: str = "qrcode_comprovante",
) -> tuple[bool, str]:
  if not Config.MAIL_USERNAME or not Config.MAIL_PASSWORD:
    return (
        False,
        "Configure MAIL_USERNAME e MAIL_PASSWORD (Senha de App) no config.py.",
    )

  msg = EmailMessage()
  msg["Subject"] = assunto
  msg["From"] = Config.MAIL_SENDER or Config.MAIL_USERNAME
  msg["To"] = destinatario
  msg.set_content(corpo_texto)

  if corpo_html:
    msg.add_alternative(corpo_html, subtype="html")

  if qr_png_bytes:
    msg.add_attachment(
        qr_png_bytes,
        maintype="image",
        subtype="png",
        filename="comprovante_qrcode.png",
        cid=qr_cid if corpo_html else None,
    )

  try:
    with smtplib.SMTP(Config.MAIL_SERVER, Config.MAIL_PORT, timeout=15) as smtp:
      smtp.starttls()
      smtp.login(Config.MAIL_USERNAME, Config.MAIL_PASSWORD)
      smtp.send_message(msg)
    return True, "E-mail enviado com sucesso."
  except Exception as exc:
    return False, f"Erro ao enviar e-mail: {exc}"


def enviar_boas_vindas(
    destinatario: str, nome: str, nickname: str = ""
) -> tuple[bool, str]:
  nick_txt = f" (@{nickname})" if nickname else ""
  assunto = "Bem-vindo ao GeekFest!"
  texto = (
      f"Olá, {nome}{nick_txt}!\n\n"
      "Sua conta no GeekFest foi criada com sucesso.\n"
      "Agora você já pode explorar as atrações, fazer inscrições, acompanhar"
      " filas de espera e receber seus comprovantes por aqui."
  )
  html = f"""
    <div style="font-family: Arial, sans-serif; line-height: 1.5;">
      <h2>Bem-vindo ao GeekFest, {nome}!</h2>
      <p>Sua conta{nick_txt} já está ativa.</p>
      <p>Você já pode acessar o sistema, inscrever-se nas atrações e acompanhar suas inscrições.</p>
    </div>
    """
  return _enviar_email(destinatario, assunto, texto, html)


def enviar_recuperacao_senha(
    destinatario: str, nome: str, link_redefinicao: str
) -> tuple[bool, str]:
  assunto = "GeekFest — Recuperação de Senha"
  texto = (
      f"Olá, {nome}!\n\n"
      "Recebemos uma solicitação para redefinir sua senha no GeekFest.\n"
      f"Acesse o link abaixo para alterar sua senha:\n{link_redefinicao}\n\n"
      "Se você não solicitou isso, ignore este e-mail."
  )
  html = f"""
    <div style="font-family: Arial, sans-serif; line-height: 1.5;">
      <h2>Recuperação de Senha — GeekFest</h2>
      <p>Olá, {nome}! Clique no botão abaixo para redefinir sua senha:</p>
      <p><a href="{link_redefinicao}" style="padding:10px 16px;background:#6c2bd9;color:#fff;text-decoration:none;border-radius:6px;">Alterar senha</a></p>
      <p>Ou copie e cole este link no navegador:<br><code>{link_redefinicao}</code></p>
      <p>Se você não pediu essa alteração, ignore este e-mail.</p>
    </div>
    """
  return _enviar_email(destinatario, assunto, texto, html)


def enviar_status_fila(
    destinatario: str, nome: str, atracao_titulo: str, posicao: int
) -> tuple[bool, str]:
  assunto = f"GeekFest — Fila de Espera: {atracao_titulo} (#{posicao})"
  texto = (
      f"Olá, {nome}!\n\n"
      f"Você está na fila de espera da atração: {atracao_titulo}.\n"
      f"Sua posição atual na fila é: #{posicao}.\n\n"
      "Assim que abrir vaga, você será notificado/promovido pela ordem da fila."
  )
  html = f"""
    <div style="font-family: Arial, sans-serif; line-height: 1.5;">
      <h2>Você está na fila de espera — GeekFest</h2>
      <p>Olá, <strong>{nome}</strong>!</p>
      <p><strong>Atração:</strong> {atracao_titulo}</p>
      <p><strong>Sua posição atual na fila:</strong> #{posicao}</p>
    </div>
    """
  return _enviar_email(destinatario, assunto, texto, html)


def enviar_comprovante_com_qrcode(
    destinatario: str,
    nome: str,
    codigo_comprovante: str,
    atracao_titulo: str,
    local_sala: str = "",
    horario: str = "",
    valor_pago: str = "Gratuito",
) -> tuple[bool, str]:
  payload_qr = (
      f"GEEKFEST|COD:{codigo_comprovante}|USER:{destinatario}|ATR:{atracao_titulo}"
  )
  qr_bytes = _gerar_qrcode_png_bytes(payload_qr)

  assunto = f"Comprovante GeekFest — {atracao_titulo} [{codigo_comprovante}]"
  texto = (
      f"Olá, {nome}!\n\n"
      "Sua inscrição/compra no GeekFest foi CONFIRMADA.\n"
      f"Código do comprovante: {codigo_comprovante}\n"
      f"Atração: {atracao_titulo}\n"
      f"Local/Sala: {local_sala or 'A confirmar'}\n"
      f"Horário: {horario or 'A confirmar'}\n"
      f"Valor: {valor_pago}\n\n"
      "O QR Code do seu comprovante está anexado neste e-mail (PNG)."
  )
  html = f"""
    <div style="font-family: Arial, sans-serif; line-height: 1.5;">
      <h2>Comprovante Confirmado — GeekFest</h2>
      <p>Olá, <strong>{nome}</strong>! Sua inscrição está confirmada.</p>
      <ul>
        <li><strong>Código:</strong> {codigo_comprovante}</li>
        <li><strong>Atração:</strong> {atracao_titulo}</li>
        <li><strong>Local/Sala:</strong> {local_sala or "A confirmar"}</li>
        <li><strong>Horário:</strong> {horario or "A confirmar"}</li>
        <li><strong>Valor:</strong> {valor_pago}</li>
      </ul>
      <p><strong>QR Code:</strong></p>
      <img src="cid:qrcode_comprovante" alt="QR Code do Comprovante" style="width:200px;height:200px;" />
    </div>
    """
  return _enviar_email(
      destinatario=destinatario,
      assunto=assunto,
      corpo_texto=texto,
      corpo_html=html,
      qr_png_bytes=qr_bytes,
      qr_cid="qrcode_comprovante",
  )


def enviar_despedida_conta(destinatario: str, nome: str) -> tuple[bool, str]:
  assunto = "Até logo — GeekFest"
  corpo_texto = (
      f"Olá, {nome}!\n\n"
      "Sua conta no GeekFest foi excluída conforme solicitado. "
      "Agradecemos por ter participado conosco e desejamos tudo de bom. "
      "Até uma próxima!"
  )
  corpo_html = f"""
    <div style="font-family: Arial, sans-serif; line-height: 1.5; color: #222;">
      <h2>Conta excluída — GeekFest</h2>
      <p>Olá, <strong>{nome}</strong>.</p>
      <p>Confirmamos que a sua conta no <strong>GeekFest</strong> foi excluída.</p>
      <p>Obrigado por fazer parte da comunidade. Esperamos te ver em futuros eventos!</p>
    </div>
    """
  return _enviar_email(destinatario, assunto, corpo_texto, corpo_html)


def enviar_confirmacao_reembolso(
    destinatario: str,
    nome: str,
    atracao_titulo: str,
    codigo_comprovante: str,
    valor_reembolsado: float,
) -> tuple[bool, str]:
  valor_txt = (
      f"R$ {float(valor_reembolsado):.2f}"
      if float(valor_reembolsado) > 0
      else "Gratuito"
  )
  assunto = f"Reembolso confirmado — {atracao_titulo} | GeekFest"
  corpo_texto = (
      f"Olá, {nome}!\n\n"
      f"Seu reembolso referente à atração '{atracao_titulo}' "
      f"(Comprovante: {codigo_comprovante}, Valor: {valor_txt}) foi processado.\n\n"
      "Equipe GeekFest"
  )
  corpo_html = f"""
    <div style="font-family: Arial, sans-serif; line-height: 1.5; color: #222;">
      <h2>Reembolso realizado — GeekFest</h2>
      <p>Olá, <strong>{nome}</strong>!</p>
      <p>Informamos que você foi <strong>reembolsado</strong> referente à inscrição abaixo:</p>
      <ul>
        <li><strong>Atração:</strong> {atracao_titulo}</li>
        <li><strong>Código:</strong> {codigo_comprovante}</li>
        <li><strong>Valor reembolsado:</strong> {valor_txt}</li>
      </ul>
      <p>Equipe GeekFest</p>
    </div>
    """
  return _enviar_email(destinatario, assunto, corpo_texto, corpo_html)


def enviar_notificacao_organizador_inscricao(
    email_organizador: str,
    nome_organizador: str,
    participante_nome: str,
    participante_nickname: str,
    participante_email: str,
    atracao_titulo: str,
    codigo_comprovante: str,
    status_inscricao: str,
) -> tuple[bool, str]:
  if not email_organizador:
    return False, "E-mail do organizador não informado."

  assunto = f"Nova inscrição em '{atracao_titulo}' — GeekFest"
  corpo_texto = (
      f"Olá, {nome_organizador or 'Organizador'}!\n\n"
      f"Uma nova inscrição foi registrada na atração '{atracao_titulo}':\n"
      f"- Participante: {participante_nome} (@{participante_nickname})\n"
      f"- E-mail: {participante_email}\n"
      f"- Status: {status_inscricao}\n"
      f"- Comprovante: {codigo_comprovante}\n"
  )
  corpo_html = f"""
    <div style="font-family: Arial, sans-serif; line-height: 1.5; color: #222;">
      <h2>Nova inscrição no seu evento — GeekFest</h2>
      <p>Olá, <strong>{nome_organizador or 'Organizador'}</strong>!</p>
      <p><strong>{participante_nome}</strong> se inscreveu na atração <strong>{atracao_titulo}</strong>.</p>
      <ul>
        <li><strong>Participante:</strong> {participante_nome} (@{participante_nickname})</li>
        <li><strong>E-mail do participante:</strong> {participante_email}</li>
        <li><strong>Status:</strong> {status_inscricao}</li>
        <li><strong>Código do comprovante:</strong> {codigo_comprovante}</li>
      </ul>
    </div>
    """
  return _enviar_email(email_organizador, assunto, corpo_texto, corpo_html)