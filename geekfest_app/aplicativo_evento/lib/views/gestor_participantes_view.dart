import 'dart:async';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:provider/provider.dart';
import '../models/atracao_model.dart';
import '../models/inscricao_model.dart';
import '../viewmodels/atracao_viewmodel.dart';
import '../widgets/comprovante_dialog.dart';

class GestorParticipantesView extends StatefulWidget {
  final Atracao atracao;
  const GestorParticipantesView({super.key, required this.atracao});

  @override
  State<GestorParticipantesView> createState() => _GestorParticipantesViewState();
}

class _GestorParticipantesViewState extends State<GestorParticipantesView> {
  Timer? _pollingTimer;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      final atracaoVM = Provider.of<AtracaoViewModel>(context, listen: false);
      atracaoVM.carregarParticipantesGestor(widget.atracao.id);
      _pollingTimer = Timer.periodic(const Duration(seconds: 4), (_) {
        if (mounted) {
          atracaoVM.carregarParticipantesGestor(widget.atracao.id, silencioso: true);
        }
      });
    });
  }

  @override
  void dispose() {
    _pollingTimer?.cancel();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final atracaoVM = Provider.of<AtracaoViewModel>(context);
    final participantes = atracaoVM.confirmadosGestor;
    final pendentes = atracaoVM.pendentesGestor;
    final fila = atracaoVM.filaGestor;

    return DefaultTabController(
      length: 3,
      child: Scaffold(
        appBar: AppBar(
          title: const Text('Participantes e Fila'),
          actions: [
            IconButton(
              tooltip: 'Gerar Lista de Convidados',
              icon: const Icon(Icons.list_alt),
              onPressed: () => _mostrarListaConvidados(context, atracaoVM.listaConvidadosTexto),
            ),
          ],
          bottom: TabBar(
            isScrollable: true,
            tabs: [
              Tab(text: 'Inscritos (${participantes.length})'),
              Tab(text: 'Pendentes PIX (${pendentes.length})'),
              Tab(text: 'Fila de Espera (${fila.length})'),
            ],
          ),
        ),
        body: atracaoVM.carregando
            ? const Center(child: CircularProgressIndicator())
            : TabBarView(
                children: [
                  participantes.isEmpty
                      ? const Center(child: Text('Nenhum participante inscrito.'))
                      : ListView.builder(
                          itemCount: participantes.length,
                          itemBuilder: (context, index) {
                            final p = participantes[index];
                            return Card(
                              margin: const EdgeInsets.symmetric(horizontal: 16, vertical: 6),
                              child: ListTile(
                                title: Text(
                                  p.participanteNome,
                                  maxLines: 1,
                                  overflow: TextOverflow.ellipsis,
                                  style: const TextStyle(fontWeight: FontWeight.bold),
                                ),
                                subtitle: Text(
                                  '@${p.participanteNickname} • ${p.participanteEmail}\nCódigo: ${p.codigoComprovante}',
                                  maxLines: 2,
                                  overflow: TextOverflow.ellipsis,
                                ),
                                isThreeLine: true,
                                trailing: IconButton(
                                  icon: const Icon(Icons.confirmation_number, color: Colors.amberAccent),
                                  onPressed: () => showDialog(
                                    context: context,
                                    builder: (_) => ComprovanteDialog(inscricao: p),
                                  ),
                                ),
                              ),
                            );
                          },
                        ),
                  pendentes.isEmpty
                      ? const Center(child: Text('Nenhum pagamento PIX pendente.'))
                      : ListView.builder(
                          itemCount: pendentes.length,
                          itemBuilder: (context, index) {
                            final p = pendentes[index];
                            final valorFormatado =
                                p.valorPago.toStringAsFixed(2).replaceAll('.', ',');

                            return Card(
                              margin: const EdgeInsets.symmetric(horizontal: 16, vertical: 6),
                              child: Padding(
                                padding: const EdgeInsets.all(12.0),
                                child: Column(
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: [
                                    Text(
                                      p.participanteNome,
                                      style: const TextStyle(
                                        fontWeight: FontWeight.bold,
                                        fontSize: 16,
                                      ),
                                    ),
                                    const SizedBox(height: 4),
                                    Text('@${p.participanteNickname} • ${p.participanteEmail}'),
                                    const SizedBox(height: 4),
                                    Text(
                                      'Valor informado: R\$ $valorFormatado',
                                      style: const TextStyle(
                                        color: Colors.amberAccent,
                                        fontWeight: FontWeight.w600,
                                      ),
                                    ),
                                    const SizedBox(height: 12),
                                    Row(
                                      mainAxisAlignment: MainAxisAlignment.end,
                                      children: [
                                        OutlinedButton.icon(
                                          style: OutlinedButton.styleFrom(
                                            foregroundColor: Colors.redAccent,
                                            side: const BorderSide(color: Colors.redAccent),
                                          ),
                                          icon: const Icon(Icons.close, size: 18),
                                          label: const Text('Recusar'),
                                          onPressed: () => _confirmarRecusa(context, atracaoVM, p),
                                        ),
                                        const SizedBox(width: 8),
                                        ElevatedButton.icon(
                                          style: ElevatedButton.styleFrom(
                                            backgroundColor: Colors.green,
                                            foregroundColor: Colors.white,
                                          ),
                                          icon: const Icon(Icons.check, size: 18),
                                          label: const Text('Confirmar PIX'),
                                          onPressed: () async {
                                            final msg = await atracaoVM.confirmarPagamentoGestor(
                                              inscricaoId: p.id,
                                              atracaoId: widget.atracao.id,
                                              usuarioId: widget.atracao.criadorId,
                                            );
                                            if (!context.mounted) return;
                                            ScaffoldMessenger.of(context).showSnackBar(
                                              SnackBar(
                                                content: Text(
                                                  msg ?? atracaoVM.erro ?? 'Erro ao confirmar PIX.',
                                                ),
                                              ),
                                            );
                                          },
                                        ),
                                      ],
                                    ),
                                  ],
                                ),
                              ),
                            );
                          },
                        ),
                  fila.isEmpty
                      ? const Center(child: Text('Fila de espera vazia.'))
                      : ListView.builder(
                          itemCount: fila.length,
                          itemBuilder: (context, index) {
                            final p = fila[index];
                            return Card(
                              margin: const EdgeInsets.symmetric(horizontal: 16, vertical: 6),
                              child: ListTile(
                                title: Text(
                                  p.participanteNome,
                                  maxLines: 1,
                                  overflow: TextOverflow.ellipsis,
                                  style: const TextStyle(fontWeight: FontWeight.bold),
                                ),
                                subtitle: Text(
                                  'Posição #${index + 1} • @${p.participanteNickname}',
                                  maxLines: 1,
                                  overflow: TextOverflow.ellipsis,
                                ),
                                trailing: ElevatedButton(
                                  style: ElevatedButton.styleFrom(backgroundColor: Colors.deepPurple),
                                  onPressed: () async {
                                    final ok = await atracaoVM.promoverDaFila(p.id, widget.atracao.id);
                                    if (!ok && context.mounted && atracaoVM.erro != null) {
                                      ScaffoldMessenger.of(context).showSnackBar(
                                        SnackBar(content: Text(atracaoVM.erro!)),
                                      );
                                    }
                                  },
                                  child: const Text('Chamar da Fila', style: TextStyle(color: Colors.white)),
                                ),
                              ),
                            );
                          },
                        ),
                ],
              ),
        bottomNavigationBar: SafeArea(
          child: Padding(
            padding: const EdgeInsets.all(16.0),
            child: SizedBox(
              height: 48,
              child: ElevatedButton.icon(
                style: ElevatedButton.styleFrom(backgroundColor: Colors.deepPurple),
                icon: const Icon(Icons.list_alt, color: Colors.white),
                label: const Text('Gerar Lista de Convidados', style: TextStyle(color: Colors.white)),
                onPressed: () => _mostrarListaConvidados(context, atracaoVM.listaConvidadosTexto),
              ),
            ),
          ),
        ),
      ),
    );
  }

  Future<void> _confirmarRecusa(
    BuildContext context,
    AtracaoViewModel atracaoVM,
    Inscricao inscricao,
  ) async {
    final confirmar = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Recusar pagamento PIX?'),
        content: Text(
          'A inscrição de ${inscricao.participanteNome} será cancelada e a vaga será liberada.',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx, false),
            child: const Text('Voltar'),
          ),
          ElevatedButton(
            style: ElevatedButton.styleFrom(backgroundColor: Colors.redAccent),
            onPressed: () => Navigator.pop(ctx, true),
            child: const Text('Recusar e Cancelar', style: TextStyle(color: Colors.white)),
          ),
        ],
      ),
    );

    if (confirmar != true) return;

    final msg = await atracaoVM.recusarPagamentoGestor(
      inscricaoId: inscricao.id,
      atracaoId: widget.atracao.id,
      usuarioId: widget.atracao.criadorId,
    );

    if (!context.mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(msg ?? atracaoVM.erro ?? 'Erro ao recusar pagamento.')),
    );
  }

  void _mostrarListaConvidados(BuildContext context, String listaTexto) {
    showDialog(
      context: context,
      builder: (_) => AlertDialog(
        title: const Text('Lista de Convidados'),
        content: SingleChildScrollView(
          child: SelectableText(listaTexto.isEmpty ? 'Nenhuma lista carregada.' : listaTexto),
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(context), child: const Text('Fechar')),
          ElevatedButton.icon(
            style: ElevatedButton.styleFrom(backgroundColor: Colors.deepPurple),
            icon: const Icon(Icons.copy, size: 16, color: Colors.white),
            label: const Text('Copiar Lista', style: TextStyle(color: Colors.white)),
            onPressed: () {
              Clipboard.setData(ClipboardData(text: listaTexto));
              Navigator.pop(context);
              ScaffoldMessenger.of(context).showSnackBar(
                const SnackBar(content: Text('Lista de convidados copiada!')),
              );
            },
          ),
        ],
      ),
    );
  }
}