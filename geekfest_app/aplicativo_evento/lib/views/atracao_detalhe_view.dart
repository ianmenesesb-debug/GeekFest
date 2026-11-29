import 'dart:async';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:provider/provider.dart';
import 'package:qr_flutter/qr_flutter.dart';
import '../models/atracao_model.dart';
import '../viewmodels/atracao_viewmodel.dart';
import '../viewmodels/auth_viewmodel.dart';
import '../widgets/comprovante_dialog.dart';
import 'atracao_form_view.dart';
import 'gestor_participantes_view.dart';

class AtracaoDetalheView extends StatefulWidget {
  final int atracaoId;
  const AtracaoDetalheView({super.key, required this.atracaoId});

  @override
  State<AtracaoDetalheView> createState() => _AtracaoDetalheViewState();
}

class _AtracaoDetalheViewState extends State<AtracaoDetalheView> {
  Timer? _pollingTimer;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      _iniciarMonitoramento();
    });
  }

  void _iniciarMonitoramento() {
    final authVM = Provider.of<AuthViewModel>(context, listen: false);
    final atracaoVM = Provider.of<AtracaoViewModel>(context, listen: false);
    final usuario = authVM.usuarioAtual;
    if (usuario == null) return;

    atracaoVM.sincronizarSilenciosamente(usuario.id);

    _pollingTimer?.cancel();
    _pollingTimer = Timer.periodic(const Duration(seconds: 3), (_) async {
      if (!mounted) return;
      final antes = atracaoVM.inscricaoNaAtracao(usuario.id, widget.atracaoId);
      final estavaPendente = antes?.aguardandoConfirmacao ?? false;

      await atracaoVM.sincronizarSilenciosamente(usuario.id);

      if (!mounted) return;
      final depois = atracaoVM.inscricaoNaAtracao(usuario.id, widget.atracaoId);
      if (estavaPendente && depois != null && depois.estaConfirmada) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            backgroundColor: Colors.green,
            content: Text('Pagamento PIX confirmado! Seu comprovante já está liberado.'),
          ),
        );
      }
    });
  }

  @override
  void dispose() {
    _pollingTimer?.cancel();
    super.dispose();
  }

  void _mostrarModalPagamento(BuildContext context, Atracao atracao, AtracaoViewModel atracaoVM) {
    final usuario = Provider.of<AuthViewModel>(context, listen: false).usuarioAtual!;
    showDialog(
      context: context,
      barrierDismissible: false,
      builder: (_) => _PixPagamentoDialog(
        atracao: atracao,
        atracaoVM: atracaoVM,
        onConfirmarPagamento: () async {
          final msg = await atracaoVM.inscrever(
            atracao: atracao,
            usuario: usuario,
            pagamentoAprovado: true,
          );
          if (context.mounted) {
            ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(msg)));
          }
        },
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final atracaoVM = Provider.of<AtracaoViewModel>(context);
    final authVM = Provider.of<AuthViewModel>(context);
    final usuario = authVM.usuarioAtual!;

    final atracao = atracaoVM.atracoesFiltradas.cast<Atracao?>().firstWhere(
          (a) => a?.id == widget.atracaoId,
          orElse: () => null,
        );

    if (atracao == null) {
      return Scaffold(
        appBar: AppBar(title: const Text('Atração')),
        body: const Center(child: Text('Atração não encontrada.')),
      );
    }

    final bool souCriador = usuario.id == atracao.criadorId;
    final minhaInscricao = atracaoVM.inscricaoNaAtracao(usuario.id, atracao.id);

    return Scaffold(
      appBar: AppBar(
        title: Text(atracao.titulo, maxLines: 1, overflow: TextOverflow.ellipsis),
        actions: [
          if (souCriador) ...[
            IconButton(
              tooltip: 'Participantes e Lista',
              icon: const Icon(Icons.people),
              onPressed: () async {
                await Navigator.push(
                  context,
                  MaterialPageRoute(builder: (_) => GestorParticipantesView(atracao: atracao)),
                );
                if (mounted) {
                  await atracaoVM.sincronizarSilenciosamente(usuario.id);
                }
              },
            ),
            IconButton(
              icon: const Icon(Icons.edit),
              onPressed: () => Navigator.push(
                context,
                MaterialPageRoute(builder: (_) => AtracaoFormView(atracaoParaEditar: atracao)),
              ),
            ),
            IconButton(
              icon: const Icon(Icons.delete),
              onPressed: () async {
                final ok = await atracaoVM.excluirAtracao(atracao.id, usuario.id);
                if (!context.mounted) return;
                if (ok) {
                  Navigator.pop(context);
                } else {
                  ScaffoldMessenger.of(context).showSnackBar(
                    SnackBar(content: Text(atracaoVM.erro ?? 'Erro ao excluir atração')),
                  );
                }
              },
            ),
          ],
        ],
      ),
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(20.0),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Expanded(
                child: SingleChildScrollView(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Chip(label: Text(atracao.categoria)),
                      const SizedBox(height: 12),
                      Text(atracao.titulo, style: const TextStyle(fontSize: 22, fontWeight: FontWeight.bold)),
                      const SizedBox(height: 8),
                      Text(
                        'Local: ${atracao.localSala}',
                        maxLines: 2,
                        overflow: TextOverflow.ellipsis,
                        style: const TextStyle(color: Colors.grey, fontSize: 15),
                      ),
                      Text(
                        'Horário: ${atracao.horario}',
                        style: const TextStyle(color: Colors.grey, fontSize: 15),
                      ),
                      const SizedBox(height: 20),
                      const Text('Descrição:', style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16)),
                      const SizedBox(height: 8),
                      Text(atracao.descricao, style: const TextStyle(fontSize: 15)),
                      const SizedBox(height: 28),
                      LinearProgressIndicator(
                        value: (atracao.vagasOcupadas / atracao.limiteVagas).clamp(0.0, 1.0),
                        backgroundColor: Colors.grey.shade800,
                        color: atracao.estaLotada ? Colors.red : Colors.green,
                      ),
                      const SizedBox(height: 8),
                      Text(
                        'Vagas: ${atracao.vagasOcupadas} de ${atracao.limiteVagas} ocupadas',
                        maxLines: 2,
                        overflow: TextOverflow.ellipsis,
                      ),
                    ],
                  ),
                ),
              ),
              const SizedBox(height: 12),
              if (minhaInscricao != null) ...[
                if (minhaInscricao.aguardandoConfirmacao)
                  Container(
                    width: double.infinity,
                    padding: const EdgeInsets.all(12),
                    decoration: BoxDecoration(
                      color: Colors.amber.withOpacity(0.15),
                      borderRadius: BorderRadius.circular(10),
                      border: Border.all(color: Colors.amberAccent),
                    ),
                    child: const Row(
                      children: [
                        Icon(Icons.hourglass_top, color: Colors.amberAccent),
                        SizedBox(width: 10),
                        Expanded(
                          child: Text(
                            'Pagamento PIX em análise. Seu comprovante será liberado assim que o organizador confirmar o recebimento.',
                            style: TextStyle(color: Colors.amberAccent, fontSize: 13),
                          ),
                        ),
                      ],
                    ),
                  )
                else
                  SizedBox(
                    width: double.infinity,
                    height: 46,
                    child: OutlinedButton.icon(
                      icon: const Icon(Icons.confirmation_number),
                      label: const Text('Gerar Comprovante'),
                      onPressed: () => showDialog(
                        context: context,
                        builder: (_) => ComprovanteDialog(inscricao: minhaInscricao),
                      ),
                    ),
                  ),
                const SizedBox(height: 10),
              ],
              if (!atracao.ehGratuito && minhaInscricao == null)
                Padding(
                  padding: const EdgeInsets.only(bottom: 8.0),
                  child: Text(
                    'Taxa de Inscrição (PIX): R\$ ${atracao.preco.toStringAsFixed(2)}',
                    style: const TextStyle(fontSize: 16, color: Colors.amberAccent, fontWeight: FontWeight.bold),
                  ),
                ),
              SizedBox(
                width: double.infinity,
                height: 50,
                child: ElevatedButton(
                  style: ElevatedButton.styleFrom(
                    backgroundColor: minhaInscricao != null
                        ? (minhaInscricao.aguardandoConfirmacao ? Colors.amber.shade800 : Colors.grey)
                        : (atracao.estaLotada ? Colors.orange.shade800 : Colors.deepPurple),
                  ),
                  onPressed: (minhaInscricao != null || atracaoVM.carregando)
                      ? null
                      : () async {
                          if (atracao.estaLotada || atracao.ehGratuito) {
                            final msg = await atracaoVM.inscrever(
                              atracao: atracao,
                              usuario: usuario,
                              pagamentoAprovado: true,
                            );
                            if (context.mounted) {
                              ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(msg)));
                            }
                          } else {
                            _mostrarModalPagamento(context, atracao, atracaoVM);
                          }
                        },
                  child: Text(
                    minhaInscricao != null
                        ? (minhaInscricao.aguardandoConfirmacao
                            ? 'Aguardando Confirmação do PIX'
                            : (minhaInscricao.naFilaDeEspera ? 'Na Fila de Espera' : 'Inscrito na Atração'))
                        : (atracao.estaLotada
                            ? 'Entrar na Fila de Espera'
                            : (atracao.ehGratuito
                                ? 'Garantir Vaga (Grátis)'
                                : 'Pagar R\$ ${atracao.preco.toStringAsFixed(2)} via PIX')),
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: const TextStyle(color: Colors.white, fontSize: 15),
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _PixPagamentoDialog extends StatefulWidget {
  final Atracao atracao;
  final AtracaoViewModel atracaoVM;
  final Future<void> Function() onConfirmarPagamento;

  const _PixPagamentoDialog({
    required this.atracao,
    required this.atracaoVM,
    required this.onConfirmarPagamento,
  });

  @override
  State<_PixPagamentoDialog> createState() => _PixPagamentoDialogState();
}

class _PixPagamentoDialogState extends State<_PixPagamentoDialog> {
  bool _carregando = true;
  bool _confirmando = false;
  String? _erro;
  dynamic _dadosPix;

  @override
  void initState() {
    super.initState();
    _carregarPix();
  }

  Future<void> _carregarPix() async {
    try {
      final dados = await widget.atracaoVM.gerarPixAtracao(widget.atracao.id);
      if (!mounted) return;
      setState(() {
        _dadosPix = dados;
        _carregando = false;
      });
    } catch (e) {
      if (!mounted) return;
      setState(() {
        _erro = e.toString();
        _carregando = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    final codigoPix = (_dadosPix is Map) ? (_dadosPix['codigo_pix']?.toString() ?? '') : '';
    final chavePix = (_dadosPix is Map) ? (_dadosPix['chave_pix']?.toString() ?? '') : '';

    return Dialog(
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(20)),
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 360),
        child: Padding(
          padding: const EdgeInsets.all(20.0),
          child: SingleChildScrollView(
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                const Row(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    Icon(Icons.pix, color: Colors.tealAccent),
                    SizedBox(width: 8),
                    Text(
                      'Pagamento via PIX',
                      style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
                    ),
                  ],
                ),
                const SizedBox(height: 16),
                if (_carregando)
                  const Padding(
                    padding: EdgeInsets.symmetric(vertical: 24.0),
                    child: Column(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        CircularProgressIndicator(),
                        SizedBox(height: 12),
                        Text('Gerando QR Code PIX...'),
                      ],
                    ),
                  )
                else if (_erro != null)
                  Padding(
                    padding: const EdgeInsets.symmetric(vertical: 12.0),
                    child: Text(
                      _erro!,
                      textAlign: TextAlign.center,
                      style: const TextStyle(color: Colors.redAccent),
                    ),
                  )
                else ...[
                  Text(
                    widget.atracao.titulo,
                    textAlign: TextAlign.center,
                    style: const TextStyle(fontWeight: FontWeight.bold),
                  ),
                  const SizedBox(height: 6),
                  Text(
                    'Valor: R\$ ${widget.atracao.preco.toStringAsFixed(2)}',
                    style: const TextStyle(
                      fontSize: 18,
                      fontWeight: FontWeight.bold,
                      color: Colors.amberAccent,
                    ),
                  ),
                  const SizedBox(height: 16),
                  Container(
                    padding: const EdgeInsets.all(12),
                    decoration: BoxDecoration(
                      color: Colors.white,
                      borderRadius: BorderRadius.circular(12),
                    ),
                    child: SizedBox(
                      width: 190,
                      height: 190,
                      child: QrImageView(
                        data: codigoPix,
                        version: QrVersions.auto,
                        size: 190.0,
                        backgroundColor: Colors.white,
                      ),
                    ),
                  ),
                  const SizedBox(height: 12),
                  Text(
                    'Chave PIX: $chavePix',
                    textAlign: TextAlign.center,
                    style: const TextStyle(fontSize: 13, color: Colors.grey),
                  ),
                  const SizedBox(height: 10),
                  OutlinedButton.icon(
                    icon: const Icon(Icons.copy, size: 18),
                    label: const Text('Copiar código PIX'),
                    onPressed: () {
                      Clipboard.setData(ClipboardData(text: codigoPix));
                      ScaffoldMessenger.of(context).showSnackBar(
                        const SnackBar(content: Text('Código PIX Copia e Cola copiado!')),
                      );
                    },
                  ),
                ],
                const SizedBox(height: 20),
                Row(
                  mainAxisAlignment: MainAxisAlignment.end,
                  children: [
                    TextButton(
                      onPressed: _confirmando ? null : () => Navigator.pop(context),
                      child: const Text('Cancelar', style: TextStyle(color: Colors.grey)),
                    ),
                    if (_erro == null && !_carregando) ...[
                      const SizedBox(width: 8),
                      ElevatedButton(
                        style: ElevatedButton.styleFrom(backgroundColor: Colors.green),
                        onPressed: _confirmando
                            ? null
                            : () async {
                                setState(() => _confirmando = true);
                                Navigator.pop(context);
                                await widget.onConfirmarPagamento();
                              },
                        child: const Text('Já paguei via PIX', style: TextStyle(color: Colors.white)),
                      ),
                    ],
                  ],
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}