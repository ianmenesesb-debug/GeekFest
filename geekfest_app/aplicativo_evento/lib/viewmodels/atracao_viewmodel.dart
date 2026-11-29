import 'package:flutter/material.dart';
import '../models/atracao_model.dart';
import '../models/inscricao_model.dart';
import '../models/usuario_model.dart';
import '../services/api_service.dart';

class AtracaoViewModel extends ChangeNotifier {
  String _categoriaSelecionada = 'Todas';
  bool _carregando = false;
  String? _erro;

  List<Atracao> _atracoes = [];
  List<Inscricao> _minhasInscricoes = [];

  List<Inscricao> _confirmadosGestor = [];
  List<Inscricao> _pendentesGestor = [];
  List<Inscricao> _filaGestor = [];
  String _listaConvidadosTexto = '';

  final List<String> categorias = [
    'Todas',
    'E-Sports',
    'Painéis',
    'Cosplay',
    'K-Pop',
  ];

  String get categoriaSelecionada => _categoriaSelecionada;
  bool get carregando => _carregando;
  String? get erro => _erro;
  List<Atracao> get atracoesFiltradas => _atracoes;
  List<Inscricao> get minhasInscricoes => _minhasInscricoes;
  List<Inscricao> get confirmadosGestor => _confirmadosGestor;
  List<Inscricao> get pendentesGestor => _pendentesGestor;
  List<Inscricao> get filaGestor => _filaGestor;
  String get listaConvidadosTexto => _listaConvidadosTexto;

  Future<void> carregarAtracoes({String? categoria, bool silencioso = false}) async {
    if (categoria != null) {
      _categoriaSelecionada = categoria;
    }
    if (!silencioso) {
      _carregando = true;
      _erro = null;
      notifyListeners();
    }
    try {
      _atracoes = await ApiService.listarAtracoes(categoria: _categoriaSelecionada);
    } catch (e) {
      if (!silencioso) _erro = e.toString();
    } finally {
      if (!silencioso) _carregando = false;
      notifyListeners();
    }
  }

  Future<void> carregarInscricoesUsuario(int usuarioId, {bool silencioso = false}) async {
    if (!silencioso) {
      _carregando = true;
      _erro = null;
      notifyListeners();
    }
    try {
      _minhasInscricoes = await ApiService.listarInscricoesUsuario(usuarioId);
    } catch (e) {
      if (!silencioso) _erro = e.toString();
    } finally {
      if (!silencioso) _carregando = false;
      notifyListeners();
    }
  }

  Future<void> sincronizarSilenciosamente(int usuarioId) async {
    try {
      final resultados = await Future.wait([
        ApiService.listarAtracoes(categoria: _categoriaSelecionada),
        ApiService.listarInscricoesUsuario(usuarioId),
      ]);
      _atracoes = resultados[0] as List<Atracao>;
      _minhasInscricoes = resultados[1] as List<Inscricao>;
      notifyListeners();
    } catch (_) {
      
    }
  }

  Inscricao? inscricaoNaAtracao(int usuarioId, int atracaoId) {
    for (final item in _minhasInscricoes) {
      if (item.usuarioId == usuarioId && item.atracaoId == atracaoId) {
        return item;
      }
    }
    return null;
  }

  Future<bool> criarAtracao({
    required String titulo,
    required String descricao,
    required String categoria,
    required String localSala,
    required String horario,
    required int limiteVagas,
    required double preco,
    String? chavePix,
    required int criadorId,
  }) async {
    _carregando = true;
    _erro = null;
    notifyListeners();
    try {
      await ApiService.criarAtracao(
        titulo: titulo,
        descricao: descricao,
        categoria: categoria,
        localSala: localSala,
        horario: horario,
        limiteVagas: limiteVagas,
        preco: preco,
        chavePix: chavePix,
        criadorId: criadorId,
      );
      await carregarAtracoes();
      return true;
    } catch (e) {
      _erro = e.toString();
      return false;
    } finally {
      _carregando = false;
      notifyListeners();
    }
  }

  Future<bool> editarAtracao({
    required int atracaoId,
    required int usuarioId,
    required String titulo,
    required String descricao,
    required String categoria,
    required String localSala,
    required String horario,
    required int limiteVagas,
    required double preco,
    String? chavePix,
  }) async {
    _carregando = true;
    _erro = null;
    notifyListeners();
    try {
      await ApiService.editarAtracao(
        atracaoId: atracaoId,
        usuarioId: usuarioId,
        titulo: titulo,
        descricao: descricao,
        categoria: categoria,
        localSala: localSala,
        horario: horario,
        limiteVagas: limiteVagas,
        preco: preco,
        chavePix: chavePix,
      );
      await carregarAtracoes();
      return true;
    } catch (e) {
      _erro = e.toString();
      return false;
    } finally {
      _carregando = false;
      notifyListeners();
    }
  }

  Future<bool> excluirAtracao(int atracaoId, int usuarioId) async {
    _carregando = true;
    _erro = null;
    notifyListeners();
    try {
      await ApiService.excluirAtracao(atracaoId: atracaoId, usuarioId: usuarioId);
      await carregarAtracoes();
      return true;
    } catch (e) {
      _erro = e.toString();
      return false;
    } finally {
      _carregando = false;
      notifyListeners();
    }
  }

  Future<dynamic> gerarPixAtracao(int atracaoId) async {
    return ApiService.gerarPixAtracao(atracaoId);
  }

  Future<String> inscrever({
    required Atracao atracao,
    required Usuario usuario,
    bool pagamentoAprovado = false,
  }) async {
    _carregando = true;
    _erro = null;
    notifyListeners();
    try {
      final msg = await ApiService.inscrever(
        usuarioId: usuario.id,
        atracaoId: atracao.id,
        pagamentoAprovado: pagamentoAprovado,
      );
      await carregarAtracoes(silencioso: true);
      await carregarInscricoesUsuario(usuario.id, silencioso: true);
      return msg;
    } catch (e) {
      _erro = e.toString();
      return _erro!;
    } finally {
      _carregando = false;
      notifyListeners();
    }
  }

  Future<bool> cancelarInscricao(int inscricaoId, int usuarioId) async {
    _carregando = true;
    _erro = null;
    notifyListeners();
    try {
      await ApiService.cancelarInscricao(inscricaoId);
      await carregarAtracoes(silencioso: true);
      await carregarInscricoesUsuario(usuarioId, silencioso: true);
      return true;
    } catch (e) {
      _erro = e.toString();
      return false;
    } finally {
      _carregando = false;
      notifyListeners();
    }
  }

  Future<void> carregarParticipantesGestor(int atracaoId, {bool silencioso = false}) async {
    if (!silencioso) {
      _carregando = true;
      _erro = null;
      notifyListeners();
    }
    try {
      final dados = await ApiService.obterParticipantesAtracao(atracaoId);
      _confirmadosGestor = dados['confirmados'] as List<Inscricao>;
      _pendentesGestor = (dados['pendentes_confirmacao'] as List<Inscricao>?) ?? [];
      _filaGestor = dados['fila_de_espera'] as List<Inscricao>;
      _listaConvidadosTexto = dados['lista_convidados_texto'] as String;
    } catch (e) {
      if (!silencioso) _erro = e.toString();
    } finally {
      if (!silencioso) _carregando = false;
      notifyListeners();
    }
  }

  Future<bool> promoverDaFila(int inscricaoId, int atracaoId) async {
    _carregando = true;
    _erro = null;
    notifyListeners();
    try {
      await ApiService.promoverDaFila(inscricaoId);
      await carregarAtracoes(silencioso: true);
      await carregarParticipantesGestor(atracaoId, silencioso: true);
      return true;
    } catch (e) {
      _erro = e.toString();
      return false;
    } finally {
      _carregando = false;
      notifyListeners();
    }
  }

  Future<String?> confirmarPagamentoGestor({
    required int inscricaoId,
    required int atracaoId,
    required int usuarioId,
  }) async {
    _erro = null;
    try {
      final msg = await ApiService.confirmarPagamento(
        inscricaoId: inscricaoId,
        usuarioId: usuarioId,
      );
      await Future.wait([
        carregarAtracoes(silencioso: true),
        carregarParticipantesGestor(atracaoId, silencioso: true),
        carregarInscricoesUsuario(usuarioId, silencioso: true),
      ]);
      return msg;
    } catch (e) {
      _erro = e.toString();
      return null;
    }
  }

  Future<String?> recusarPagamentoGestor({
    required int inscricaoId,
    required int atracaoId,
    required int usuarioId,
  }) async {
    _erro = null;
    try {
      final msg = await ApiService.recusarPagamento(
        inscricaoId: inscricaoId,
        usuarioId: usuarioId,
      );
      await Future.wait([
        carregarAtracoes(silencioso: true),
        carregarParticipantesGestor(atracaoId, silencioso: true),
        carregarInscricoesUsuario(usuarioId, silencioso: true),
      ]);
      return msg;
    } catch (e) {
      _erro = e.toString();
      return null;
    }
  }
}