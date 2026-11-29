class Atracao {
  final int id;
  final String titulo;
  final String descricao;
  final String categoria;
  final String localSala;
  final String horario;
  int vagasOcupadas;
  final int limiteVagas;
  final int criadorId;
  final double preco;
  final String chavePix;

  Atracao({
    required this.id,
    required this.titulo,
    required this.descricao,
    required this.categoria,
    required this.localSala,
    required this.horario,
    required this.vagasOcupadas,
    required this.limiteVagas,
    required this.criadorId,
    this.preco = 0.0,
    this.chavePix = '',
  });

  bool get estaLotada => vagasOcupadas >= limiteVagas;
  bool get ehGratuito => preco <= 0.0;

  static double _parseDouble(dynamic valor) {
    if (valor == null) return 0.0;
    if (valor is num) return valor.toDouble();
    return double.tryParse(valor.toString().replaceAll(',', '.')) ?? 0.0;
  }

  factory Atracao.fromJson(Map<String, dynamic> json) {
    return Atracao(
      id: json['id'] as int,
      titulo: (json['titulo'] ?? '').toString(),
      descricao: (json['descricao'] ?? '').toString(),
      categoria: (json['categoria'] ?? 'E-Sports').toString(),
      localSala: (json['local_sala'] ?? '').toString(),
      horario: (json['horario'] ?? '').toString(),
      vagasOcupadas: (json['vagas_ocupadas'] ?? 0) as int,
      limiteVagas: (json['limite_vagas'] ?? 30) as int,
      criadorId: (json['criador_id'] ?? 0) as int,
      preco: _parseDouble(json['preco']),
      chavePix: (json['chave_pix'] ?? '').toString(),
    );
  }
}