codigo = """import 'dart:convert';
import 'package:http/http.dart' as http;
import '../models/atracao_model.dart';
import '../models/inscricao_model.dart';
import '../models/usuario_model.dart';

class ApiException implements Exception {
  final String mensagem;
  ApiException(this.mensagem);

  @override
  String toString() => mensagem;
}

class ApiService {
  static const String baseUrl = 'http://10.0.2.2:5000';

  static Map<String, dynamic> _decodificarResposta(http.Response response) {
    Map<String, dynamic> data = {};
    if (response.body.isNotEmpty) {
      final decoded = jsonDecode(response.body);
      if (decoded is Map<String, dynamic>) {
        data = decoded;
      }
    }
    if (response.statusCode < 200 || response.statusCode >= 300) {
      throw ApiException(
        data['erro']?.toString() ?? 'Erro na comunicação com o servidor.',
      );
    }
    return data;
  }

  static Future<Usuario> login(String email, String senha) async {
    final res = await http.post(
      Uri.parse('$baseUrl/auth/login'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({'email': email, 'senha': senha}),
    );
    final data = _decodificarResposta(res);
    return Usuario.fromJson(data['usuario'] as Map<String, dynamic>);
  }

  static Future<Usuario> cadastrar({
    required String nome,
    required String nicknameGeek,
    required String email,
    required String senha,
  }) async {
    final res = await http.post(
      Uri.parse('$baseUrl/auth/cadastro'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({
        'nome': nome,
        'nickname_geek': nicknameGeek,
        'email': email,
        'senha': senha,
      }),
    );
    final data = _decodificarResposta(res);
    return Usuario.fromJson(data['usuario'] as Map<String, dynamic>);
  }

  static Future<String> recuperarSenha(String email) async {
    final res = await http.post(
      Uri.parse('$baseUrl/auth/recuperar-senha'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({'email': email}),
    );
    final data = _decodificarResposta(res);
    return data['mensagem']?.toString() ?? 'Instruções enviadas.';
  }

  static Future<void> logout() async {
    final res = await http.post(
      Uri.parse('$baseUrl/auth/logout'),
      headers: {'Content-Type': 'application/json'},
    );
    _decodificarResposta(res);
  }

  static Future<List<Atracao>> listarAtracoes({String? categoria}) async {
    final uri = (categoria != null && categoria.isNotEmpty && categoria != 'Todas')
        ? Uri.parse('$baseUrl/atracoes')
            .replace(queryParameters: {'categoria': categoria})
        : Uri.parse('$baseUrl/atracoes');
    final res = await http.get(uri);
    final data = _decodificarResposta(res);
    final lista = (data['atracoes'] as List<dynamic>? ?? []);
    return lista
        .map((item) => Atracao.fromJson(item as Map<String, dynamic>))
        .toList();
  }

  static Future<Atracao> criarAtracao({
    required String titulo,
    required String descricao,
    required String categoria,
    required String localSala,
    required String horario,
    required int limiteVagas,
    required double preco,
    required int criadorId,
  }) async {
    final res = await http.post(
      Uri.parse('$baseUrl/atracoes'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({
        'titulo': titulo,
        'descricao': descricao,
        'categoria': categoria,
        'local_sala': localSala,
        'horario': horario,
        'limite_vagas': limiteVagas,
        'preco': preco,
        'criador_id': criadorId,
      }),
    );
    final data = _decodificarResposta(res);
    return Atracao.fromJson(data['atracao'] as Map<String, dynamic>);
  }

  static Future<Atracao> editarAtracao({
    required int atracaoId,
    required int usuarioId,
    required String titulo,
    required String descricao,
    required String categoria,
    required String localSala,
    required String horario,
    required int limiteVagas,
    required double preco,
  }) async {
    final res = await http.put(
      Uri.parse('$baseUrl/atracoes/$atracaoId'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({
        'usuario_id': usuarioId,
        'titulo': titulo,
        'descricao': descricao,
        'categoria': categoria,
        'local_sala': localSala,
        'horario': horario,
        'limite_vagas': limiteVagas,
        'preco': preco,
      }),
    );
    final data = _decodificarResposta(res);
    return Atracao.fromJson(data['atracao'] as Map<String, dynamic>);
  }

  static Future<void> excluirAtracao({
    required int atracaoId,
    required int usuarioId,
  }) async {
    final uri = Uri.parse('$baseUrl/atracoes/$atracaoId')
        .replace(queryParameters: {'usuario_id': usuarioId.toString()});
    final res = await http.delete(uri);
    _decodificarResposta(res);
  }

  static Future<String> inscrever({
    required int usuarioId,
    required int atracaoId,
    required bool pagamentoAprovado,
  }) async {
    final res = await http.post(
      Uri.parse('$baseUrl/inscricoes'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({
        'usuario_id': usuarioId,
        'atracao_id': atracaoId,
        'pagamento_aprovado': pagamentoAprovado,
      }),
    );
    final data = _decodificarResposta(res);
    return data['mensagem']?.toString() ?? 'Inscrição processada.';
  }

  static Future<List<Inscricao>> listarInscricoesUsuario(int usuarioId) async {
    final res = await http.get(
      Uri.parse('$baseUrl/inscricoes/usuario/$usuarioId'),
    );
    final data = _decodificarResposta(res);
    final lista = (data['inscricoes'] as List<dynamic>? ?? []);
    return lista
        .map((item) => Inscricao.fromJson(item as Map<String, dynamic>))
        .toList();
  }

  static Future<void> cancelarInscricao(int inscricaoId) async {
    final res = await http.delete(
      Uri.parse('$baseUrl/inscricoes/$inscricaoId'),
    );
    _decodificarResposta(res);
  }

  static Future> obterParticipantesAtracao(
    int atracaoId,
  ) async {
    final res = await http.get(
      Uri.parse('$baseUrl/atracoes/$atracaoId/participantes'),
    );
    final data = _decodificarResposta(res);
    final confirmadosRaw = (data['confirmados'] as List<dynamic>? ?? []);
    final filaRaw = (data['fila_de_espera'] as List<dynamic>? ?? []);
    return {
      'confirmados': confirmadosRaw
          .map((item) => Inscricao.fromJson(item as Map<String, dynamic>))
          .toList(),
      'fila_de_espera': filaRaw
          .map((item) => Inscricao.fromJson(item as Map<String, dynamic>))
          .toList(),
      'lista_convidados_texto':
          (data['lista_convidados_texto'] ?? '').toString(),
    };
  }

  static Future<void> promoverDaFila(int inscricaoId) async {
    final res = await http.post(
      Uri.parse('$baseUrl/inscricoes/$inscricaoId/promover'),
      headers: {'Content-Type': 'application/json'},
    );
    _decodificarResposta(res);
  }
}
"""

with open("lib/services/api_service.dart", "w", encoding="utf-8") as f:
    f.write(codigo)

print("api_service.dart atualizado com sucesso.")