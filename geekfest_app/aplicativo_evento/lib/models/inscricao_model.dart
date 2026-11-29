class Inscricao {
  final int id;
  final String codigoComprovante;
  final int atracaoId;
  final String atracaoTitulo;
  final String localSala;
  final String horario;
  final int usuarioId;
  final String participanteNome;
  final String participanteNickname;
  final String participanteEmail;
  String status;
  String statusPagamento;
  final double valorPago;

  Inscricao({
    required this.id,
    required this.codigoComprovante,
    required this.atracaoId,
    required this.atracaoTitulo,
    required this.localSala,
    required this.horario,
    required this.usuarioId,
    required this.participanteNome,
    required this.participanteNickname,
    required this.participanteEmail,
    this.status = 'Confirmada',
    this.statusPagamento = 'Gratuito',
    this.valorPago = 0.0,
  });

  bool get naFilaDeEspera => status == 'Fila de Espera';
  bool get aguardandoConfirmacao => status == 'Aguardando Confirmação';
  bool get estaConfirmada => status == 'Confirmada';

  static double _parseDouble(dynamic valor) {
    if (valor == null) return 0.0;
    if (valor is num) return valor.toDouble();
    return double.tryParse(valor.toString().replaceAll(',', '.')) ?? 0.0;
  }

  factory Inscricao.fromJson(Map<String, dynamic> json) {
    return Inscricao(
      id: json['id'] as int,
      codigoComprovante: (json['codigo_comprovante'] ?? '').toString(),
      atracaoId: (json['atracao_id'] ?? 0) as int,
      atracaoTitulo: (json['atracao_titulo'] ?? '').toString(),
      localSala: (json['local_sala'] ?? '').toString(),
      horario: (json['horario'] ?? '').toString(),
      usuarioId: (json['usuario_id'] ?? 0) as int,
      participanteNome: (json['participante_nome'] ?? '').toString(),
      participanteNickname: (json['participante_nickname'] ?? '').toString(),
      participanteEmail: (json['participante_email'] ?? '').toString(),
      status: (json['status'] ?? 'Confirmada').toString(),
      statusPagamento: (json['status_pagamento'] ?? 'Gratuito').toString(),
      valorPago: _parseDouble(json['valor_pago']),
    );
  }
}