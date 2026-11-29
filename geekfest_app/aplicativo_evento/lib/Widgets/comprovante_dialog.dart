import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import '../models/inscricao_model.dart';

class ComprovanteDialog extends StatelessWidget {
  final Inscricao inscricao;
  const ComprovanteDialog({super.key, required this.inscricao});

  @override
  Widget build(BuildContext context) {
    final textoComprovante = [
      'COMPROVANTE - GEEKFEST 2026',
      'Código: ${inscricao.codigoComprovante}',
      'Status: ${inscricao.status}',
      'Atração: ${inscricao.atracaoTitulo}',
      'Local: ${inscricao.localSala} (${inscricao.horario})',
      'Participante: ${inscricao.participanteNome} (@${inscricao.participanteNickname})',
      'Pagamento: ${inscricao.statusPagamento}',
    ].join('\n');

    return AlertDialog(
      title: const Text('Comprovante de Inscrição'),
      content: Column(
        mainAxisSize: MainAxisSize.min,
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text('Código: ${inscricao.codigoComprovante}', style: const TextStyle(fontWeight: FontWeight.bold)),
          const SizedBox(height: 6),
          Text('Status: ${inscricao.status}'),
          Text('Atração: ${inscricao.atracaoTitulo}'),
          Text('Local: ${inscricao.localSala} • ${inscricao.horario}'),
          Text('Participante: ${inscricao.participanteNome} (@${inscricao.participanteNickname})'),
          Text(
            inscricao.valorPago > 0
                ? 'Pagamento: ${inscricao.statusPagamento} (R\$ ${inscricao.valorPago.toStringAsFixed(2)})'
                : 'Pagamento: ${inscricao.statusPagamento}',
          ),
        ],
      ),
      actions: [
        TextButton(
          onPressed: () => Navigator.pop(context),
          child: const Text('Fechar'),
        ),
        ElevatedButton.icon(
          style: ElevatedButton.styleFrom(backgroundColor: Colors.deepPurple),
          icon: const Icon(Icons.copy, size: 16, color: Colors.white),
          label: const Text('Gerar / Copiar', style: TextStyle(color: Colors.white)),
          onPressed: () {
            Clipboard.setData(ClipboardData(text: textoComprovante));
            Navigator.pop(context);
            ScaffoldMessenger.of(context).showSnackBar(
              const SnackBar(content: Text('Comprovante gerado e copiado!')),
            );
          },
        ),
      ],
    );
  }
}