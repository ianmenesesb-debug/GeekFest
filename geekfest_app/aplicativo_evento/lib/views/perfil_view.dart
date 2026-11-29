import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'package:provider/provider.dart';
import '../viewmodels/atracao_viewmodel.dart';
import '../viewmodels/auth_viewmodel.dart';
import '../widgets/comprovante_dialog.dart';

class PerfilView extends StatefulWidget {
  const PerfilView({super.key});

  @override
  State<PerfilView> createState() => _PerfilViewState();
}

class _PerfilViewState extends State<PerfilView> {
  
  static const String _baseUrl = 'http://127.0.0.1:5000';
  List<dynamic> _eventosOrganizador = [];

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      final user = Provider.of<AuthViewModel>(context, listen: false).usuarioAtual;
      if (user != null) {
        Provider.of<AtracaoViewModel>(context, listen: false).carregarInscricoesUsuario(user.id);
        _carregarEventosOrganizador(user.id);
      }
    });
  }

  Future<void> _carregarEventosOrganizador(int usuarioId) async {
    try {
      final res = await http.get(
        Uri.parse('$_baseUrl/organizador/$usuarioId/inscricoes'),
        headers: {'Content-Type': 'application/json'},
      );
      if (res.statusCode >= 200 && res.statusCode < 300 && mounted) {
        final data = jsonDecode(res.body) as Map<String, dynamic>;
        setState(() {
          _eventosOrganizador = (data['eventos'] as List<dynamic>?) ?? [];
        });
      }
    } catch (_) {
      
    }
  }

  void _mostrarMsg(String texto) {
    if (!mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(texto)));
  }

  Future<void> _pedirReembolso(int inscricaoId, int usuarioId) async {
    try {
      final atracaoVM = Provider.of<AtracaoViewModel>(context, listen: false);
      final res = await http.post(
        Uri.parse('$_baseUrl/inscricoes/$inscricaoId/reembolso'),
        headers: {'Content-Type': 'application/json'},
      );
      final data = jsonDecode(res.body) as Map<String, dynamic>;
      if (res.statusCode >= 200 && res.statusCode < 300) {
        await atracaoVM.carregarInscricoesUsuario(usuarioId);
        _mostrarMsg(data['mensagem']?.toString() ?? 'Reembolso realizado com sucesso!');
      } else {
        _mostrarMsg(data['erro']?.toString() ?? 'Erro ao pedir reembolso.');
      }
    } catch (e) {
      _mostrarMsg('Erro de conexão ao pedir reembolso: $e');
    }
  }

  Future<void> _sairDaFila(int inscricaoId, int usuarioId) async {
    try {
      final atracaoVM = Provider.of<AtracaoViewModel>(context, listen: false);
      final res = await http.post(
        Uri.parse('$_baseUrl/inscricoes/$inscricaoId/sair-fila'),
        headers: {'Content-Type': 'application/json'},
      );
      final data = jsonDecode(res.body) as Map<String, dynamic>;
      if (res.statusCode >= 200 && res.statusCode < 300) {
        await atracaoVM.carregarInscricoesUsuario(usuarioId);
        _mostrarMsg(data['mensagem']?.toString() ?? 'Você saiu da fila de espera.');
      } else {
        _mostrarMsg(data['erro']?.toString() ?? 'Erro ao sair da fila.');
      }
    } catch (e) {
      _mostrarMsg('Erro de conexão ao sair da fila: $e');
    }
  }

  Future<void> _excluirConta(int usuarioId) async {
    final confirmar = await showDialog<bool>(
      context: context,
      barrierDismissible: false,
      builder: (ctx) => AlertDialog(
        title: const Text('Excluir conta'),
        content: const Text('Tem certeza que realmente quer excluir a sua conta?'),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx, false),
            child: const Text('Não'),
          ),
          ElevatedButton(
            style: ElevatedButton.styleFrom(backgroundColor: Colors.red),
            onPressed: () => Navigator.pop(ctx, true),
            child: const Text('Sim'),
          ),
        ],
      ),
    );

    if (confirmar != true || !mounted) return;

    try {
      final authVM = Provider.of<AuthViewModel>(context, listen: false);
      final res = await http.post(
        Uri.parse('$_baseUrl/auth/conta/$usuarioId'),
        headers: {'Content-Type': 'application/json'},
      );
      final data = jsonDecode(res.body) as Map<String, dynamic>;
      if (res.statusCode >= 200 && res.statusCode < 300) {
        _mostrarMsg(data['mensagem']?.toString() ?? 'Conta excluída com sucesso.');
        await authVM.logout();
        if (mounted) {
          Navigator.popUntil(context, (route) => route.isFirst);
        }
      } else {
        _mostrarMsg(data['erro']?.toString() ?? 'Erro ao excluir conta.');
      }
    } catch (e) {
      _mostrarMsg('Erro de conexão ao excluir conta: $e');
    }
  }

  @override
  Widget build(BuildContext context) {
    final authVM = Provider.of<AuthViewModel>(context);
    final atracaoVM = Provider.of<AtracaoViewModel>(context);
    final user = authVM.usuarioAtual;
    final inscricoes = atracaoVM.minhasInscricoes;

    final totalInscritosNosMeusEventos = _eventosOrganizador.fold<int>(
      0,
      (soma, ev) => soma + (((ev as Map<String, dynamic>)['inscritos'] as List?)?.length ?? 0),
    );

    return Scaffold(
      appBar: AppBar(title: const Text('Meu Perfil & Inscrições')),
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(16.0),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Card(
                child: Padding(
                  padding: const EdgeInsets.all(16.0),
                  child: Row(
                    children: [
                      const CircleAvatar(radius: 30, child: Icon(Icons.person, size: 30)),
                      const SizedBox(width: 16),
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              user?.nome ?? '',
                              maxLines: 1,
                              overflow: TextOverflow.ellipsis,
                              style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
                            ),
                            Text(
                              '@${user?.nicknameGeek ?? ''}',
                              maxLines: 1,
                              overflow: TextOverflow.ellipsis,
                              style: const TextStyle(color: Colors.grey),
                            ),
                            Text(
                              user?.email ?? '',
                              maxLines: 1,
                              overflow: TextOverflow.ellipsis,
                            ),
                          ],
                        ),
                      ),
                    ],
                  ),
                ),
              ),
              if (_eventosOrganizador.isNotEmpty) ...[
                const SizedBox(height: 12),
                Card(
                  color: Colors.deepPurple.shade900,
                  child: ListTile(
                    leading: const Icon(Icons.groups, color: Colors.amberAccent),
                    title: Text(
                      'Meus Eventos (Organizador) • ${_eventosOrganizador.length}',
                      style: const TextStyle(fontWeight: FontWeight.bold),
                    ),
                    subtitle: Text(
                      '$totalInscritosNosMeusEventos conta(s) inscrita(s) — toque para ver',
                    ),
                    trailing: const Icon(Icons.chevron_right),
                    onTap: () async {
                      await Navigator.push(
                        context,
                        MaterialPageRoute(
                          builder: (_) => OrganizadorEventosView(
                            eventosIniciais: _eventosOrganizador,
                          ),
                        ),
                      );
                      if (user != null) {
                        _carregarEventosOrganizador(user.id);
                      }
                    },
                  ),
                ),
              ],
              const SizedBox(height: 20),
              const Text('Minhas Inscrições em Atividades', style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
              const SizedBox(height: 10),
              Expanded(
                child: atracaoVM.carregando && inscricoes.isEmpty
                    ? const Center(child: CircularProgressIndicator())
                    : inscricoes.isEmpty
                        ? const Center(child: Text('Você ainda não se inscreveu em nenhuma atração.'))
                        : ListView.builder(
                            itemCount: inscricoes.length,
                            itemBuilder: (context, index) {
                              final insc = inscricoes[index];
                              final ehFila = insc.status == 'Fila de Espera';
                              final ehConfirmada = insc.status == 'Confirmada';

                              return Card(
                                child: ListTile(
                                  title: Text(
                                    insc.atracaoTitulo,
                                    maxLines: 2,
                                    overflow: TextOverflow.ellipsis,
                                  ),
                                  subtitle: Text(
                                    '${insc.localSala} • ${insc.horario}\n'
                                    '${insc.status} • ${insc.statusPagamento}',
                                    maxLines: 2,
                                    overflow: TextOverflow.ellipsis,
                                  ),
                                  isThreeLine: true,
                                  trailing: Row(
                                    mainAxisSize: MainAxisSize.min,
                                    children: [
                                      if (ehConfirmada)
                                        IconButton(
                                          tooltip: 'Pedir Reembolso',
                                          icon: const Icon(Icons.currency_exchange, color: Colors.orangeAccent),
                                          onPressed: user == null
                                              ? null
                                              : () => _pedirReembolso(insc.id, user.id),
                                        ),
                                      if (ehFila)
                                        IconButton(
                                          tooltip: 'Sair da Fila',
                                          icon: const Icon(Icons.exit_to_app, color: Colors.amber),
                                          onPressed: user == null
                                              ? null
                                              : () => _sairDaFila(insc.id, user.id),
                                        ),
                                      IconButton(
                                        tooltip: 'Gerar Comprovante',
                                        icon: const Icon(Icons.confirmation_number, color: Colors.amberAccent),
                                        onPressed: () => showDialog(
                                          context: context,
                                          builder: (_) => ComprovanteDialog(inscricao: insc),
                                        ),
                                      ),
                                      IconButton(
                                        tooltip: 'Cancelar Inscrição',
                                        icon: const Icon(Icons.cancel, color: Colors.redAccent),
                                        onPressed: user == null
                                            ? null
                                            : () async {
                                                await atracaoVM.cancelarInscricao(insc.id, user.id);
                                              },
                                      ),
                                    ],
                                  ),
                                ),
                              );
                            },
                          ),
              ),
              SizedBox(
                width: double.infinity,
                height: 50,
                child: OutlinedButton.icon(
                  style: OutlinedButton.styleFrom(foregroundColor: Colors.red),
                  icon: const Icon(Icons.logout),
                  label: const Text('Encerrar Sessão (Logoff)'),
                  onPressed: () async {
                    await authVM.logout();
                    if (context.mounted) {
                      Navigator.popUntil(context, (route) => route.isFirst);
                    }
                  },
                ),
              ),
              const SizedBox(height: 10),
              SizedBox(
                width: double.infinity,
                height: 50,
                child: ElevatedButton.icon(
                  style: ElevatedButton.styleFrom(
                    backgroundColor: Colors.red,
                    foregroundColor: Colors.white,
                  ),
                  icon: const Icon(Icons.delete_forever),
                  label: const Text('Excluir conta'),
                  onPressed: user == null ? null : () => _excluirConta(user.id),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class OrganizadorEventosView extends StatefulWidget {
  final List<dynamic> eventosIniciais;

  const OrganizadorEventosView({
    super.key,
    this.eventosIniciais = const [],
  });

  @override
  State<OrganizadorEventosView> createState() => _OrganizadorEventosViewState();
}

class _OrganizadorEventosViewState extends State<OrganizadorEventosView> {
  static const String _baseUrl = 'http://127.0.0.1:5000';
  bool _carregando = false;
  String? _erro;
  late List<dynamic> _eventos;

  @override
  void initState() {
    super.initState();
    _eventos = List<dynamic>.from(widget.eventosIniciais);
    _atualizarEventos();
  }

  Future<void> _atualizarEventos() async {
    final user = Provider.of<AuthViewModel>(context, listen: false).usuarioAtual;
    if (user == null) return;

    setState(() {
      _carregando = _eventos.isEmpty;
      _erro = null;
    });

    try {
      final res = await http.get(
        Uri.parse('$_baseUrl/organizador/${user.id}/inscricoes'),
        headers: {'Content-Type': 'application/json'},
      );
      final data = jsonDecode(res.body) as Map<String, dynamic>;

      if (res.statusCode >= 200 && res.statusCode < 300 && mounted) {
        setState(() {
          _eventos = (data['eventos'] as List<dynamic>?) ?? [];
          _carregando = false;
        });
      } else if (mounted) {
        setState(() {
          _erro = data['erro']?.toString() ?? 'Erro ao carregar eventos.';
          _carregando = false;
        });
      }
    } catch (e) {
      if (mounted) {
        setState(() {
          _erro = 'Erro de conexão: $e';
          _carregando = false;
        });
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Inscritos nos Meus Eventos'),
        actions: [
          IconButton(
            tooltip: 'Atualizar',
            icon: const Icon(Icons.refresh),
            onPressed: _atualizarEventos,
          ),
        ],
      ),
      body: _carregando
          ? const Center(child: CircularProgressIndicator())
          : _erro != null
              ? Center(child: Text(_erro!))
              : _eventos.isEmpty
                  ? const Center(child: Text('Você ainda não criou nenhum evento.'))
                  : ListView.builder(
                      padding: const EdgeInsets.all(16),
                      itemCount: _eventos.length,
                      itemBuilder: (context, index) {
                        final evento = _eventos[index] as Map<String, dynamic>;
                        final inscritos = (evento['inscritos'] as List<dynamic>?) ?? [];

                        return Card(
                          margin: const EdgeInsets.only(bottom: 12),
                          child: ExpansionTile(
                            initiallyExpanded: true,
                            leading: const Icon(Icons.event_available, color: Colors.deepPurpleAccent),
                            title: Text(
                              evento['titulo']?.toString() ?? 'Evento',
                              style: const TextStyle(fontWeight: FontWeight.bold),
                            ),
                            subtitle: Text('${inscritos.length} conta(s) inscrita(s)'),
                            children: inscritos.isEmpty
                                ? const [
                                    Padding(
                                      padding: EdgeInsets.all(16.0),
                                      child: Text('Nenhuma conta inscrita neste evento ainda.'),
                                    ),
                                  ]
                                : inscritos.map((item) {
                                    final insc = item as Map<String, dynamic>;
                                    final status = insc['status']?.toString() ?? '';
                                    final ehConfirmada = status == 'Confirmada';
                                    final nome = insc['nome']?.toString() ?? '?';

                                    return ListTile(
                                      leading: CircleAvatar(
                                        child: Text(
                                          nome.isNotEmpty ? nome[0].toUpperCase() : '?',
                                        ),
                                      ),
                                      title: Text('$nome (@${insc['nickname_geek'] ?? ''})'),
                                      subtitle: Text(
                                        '${insc['email'] ?? ''}\n'
                                        'Status: $status • Pagamento: ${insc['status_pagamento'] ?? '-'} • Cód: ${insc['codigo_comprovante'] ?? '-'}',
                                      ),
                                      isThreeLine: true,
                                      trailing: Chip(
                                        label: Text(status, style: const TextStyle(fontSize: 12)),
                                        backgroundColor: ehConfirmada
                                            ? Colors.green.shade800
                                            : Colors.orange.shade800,
                                      ),
                                    );
                                  }).toList(),
                          ),
                        );
                      },
                    ),
    );
  }
}