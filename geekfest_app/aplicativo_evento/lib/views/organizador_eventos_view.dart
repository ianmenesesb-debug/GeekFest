import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'package:provider/provider.dart';
import '../viewmodels/auth_viewmodel.dart';

class OrganizadorEventosView extends StatefulWidget {
  const OrganizadorEventosView({super.key});

  @override
  State<OrganizadorEventosView> createState() => _OrganizadorEventosViewState();
}

class _OrganizadorEventosViewState extends State<OrganizadorEventosView> {
  static const String _baseUrl = 'http://127.0.0.1:5000';
  bool _carregando = true;
  String? _erro;
  List<dynamic> _eventos = [];

  @override
  void initState() {
    super.initState();
    _carregarEventosOrganizador();
  }

  Future<void> _carregarEventosOrganizador() async {
    final user = Provider.of<AuthViewModel>(context, listen: false).usuarioAtual;
    if (user == null) {
      setState(() {
        _carregando = false;
        _erro = 'Usuário não autenticado.';
      });
      return;
    }

    setState(() {
      _carregando = true;
      _erro = null;
    });

    try {
      final res = await http.get(
        Uri.parse('$_baseUrl/organizador/${user.id}/inscricoes'),
        headers: {'Content-Type': 'application/json'},
      );
      final data = jsonDecode(res.body) as Map<String, dynamic>;

      if (res.statusCode >= 200 && res.statusCode < 300) {
        setState(() {
          _eventos = (data['eventos'] as List<dynamic>?) ?? [];
          _carregando = false;
        });
      } else {
        setState(() {
          _erro = data['erro']?.toString() ?? 'Erro ao carregar eventos.';
          _carregando = false;
        });
      }
    } catch (e) {
      setState(() {
        _erro = 'Erro de conexão: $e';
        _carregando = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Meus Eventos (Organizador)'),
        actions: [
          IconButton(
            tooltip: 'Atualizar',
            icon: const Icon(Icons.refresh),
            onPressed: _carregarEventosOrganizador,
          ),
        ],
      ),
      body: _carregando
          ? const Center(child: CircularProgressIndicator())
          : _erro != null
              ? Center(child: Text(_erro!))
              : _eventos.isEmpty
                  ? const Center(
                      child: Padding(
                        padding: EdgeInsets.all(24.0),
                        child: Text(
                          'Você ainda não criou nenhum evento como organizador.',
                          textAlign: TextAlign.center,
                        ),
                      ),
                    )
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

                                    return ListTile(
                                      leading: CircleAvatar(
                                        child: Text(
                                          (insc['nome']?.toString() ?? '?')
                                              .substring(0, 1)
                                              .toUpperCase(),
                                        ),
                                      ),
                                      title: Text(
                                        '${insc['nome']} (@${insc['nickname_geek']})',
                                      ),
                                      subtitle: Text(
                                        '${insc['email']}\n'
                                        'Status: $status • Pagamento: ${insc['status_pagamento'] ?? '-'} • Cód: ${insc['codigo_comprovante'] ?? '-'}',
                                      ),
                                      isThreeLine: true,
                                      trailing: Chip(
                                        label: Text(
                                          status,
                                          style: const TextStyle(fontSize: 12),
                                        ),
                                        backgroundColor: ehConfirmada
                                            ? Colors.green.withOpacity(0.2)
                                            : Colors.orange.withOpacity(0.2),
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