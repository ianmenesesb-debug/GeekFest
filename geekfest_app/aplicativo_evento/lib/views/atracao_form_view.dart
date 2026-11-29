import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../models/atracao_model.dart';
import '../viewmodels/atracao_viewmodel.dart';
import '../viewmodels/auth_viewmodel.dart';

class AtracaoFormView extends StatefulWidget {
  final Atracao? atracaoParaEditar;
  const AtracaoFormView({super.key, this.atracaoParaEditar});

  @override
  State<AtracaoFormView> createState() => _AtracaoFormViewState();
}

class _AtracaoFormViewState extends State<AtracaoFormView> {
  final _formKey = GlobalKey<FormState>();
  late TextEditingController _tituloController;
  late TextEditingController _descController;
  late TextEditingController _localController;
  late TextEditingController _horarioController;
  late TextEditingController _limiteController;
  late TextEditingController _precoController;
  late TextEditingController _chavePixController;
  String _categoria = 'E-Sports';

  bool get _ehEventoPago {
    final valor = double.tryParse(_precoController.text.replaceAll(',', '.')) ?? 0.0;
    return valor > 0.0;
  }

  @override
  void initState() {
    super.initState();
    final a = widget.atracaoParaEditar;
    _tituloController = TextEditingController(text: a?.titulo ?? '');
    _descController = TextEditingController(text: a?.descricao ?? '');
    _localController = TextEditingController(text: a?.localSala ?? '');
    _horarioController = TextEditingController(text: a?.horario ?? '');
    _limiteController = TextEditingController(text: a?.limiteVagas.toString() ?? '30');
    _precoController = TextEditingController(text: a?.preco.toStringAsFixed(2) ?? '0.00');
    _chavePixController = TextEditingController(text: a?.chavePix ?? '');
    if (a != null) _categoria = a.categoria;
  }

  @override
  void dispose() {
    _tituloController.dispose();
    _descController.dispose();
    _localController.dispose();
    _horarioController.dispose();
    _limiteController.dispose();
    _precoController.dispose();
    _chavePixController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final atracaoVM = Provider.of<AtracaoViewModel>(context);
    final authVM = Provider.of<AuthViewModel>(context, listen: false);
    final bool editando = widget.atracaoParaEditar != null;

    return Scaffold(
      appBar: AppBar(title: Text(editando ? 'Editar Atração' : 'Nova Atração')),
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(20.0),
          child: Form(
            key: _formKey,
            child: ListView(
              children: [
                TextFormField(
                  controller: _tituloController,
                  decoration: const InputDecoration(labelText: 'Título da Atração', border: OutlineInputBorder()),
                  validator: (v) => (v == null || v.trim().isEmpty) ? 'Obrigatório' : null,
                ),
                const SizedBox(height: 16),
                DropdownButtonFormField<String>(
                  value: _categoria,
                  decoration: const InputDecoration(labelText: 'Categoria', border: OutlineInputBorder()),
                  items: ['E-Sports', 'Painéis', 'Cosplay', 'K-Pop']
                      .map((c) => DropdownMenuItem(value: c, child: Text(c)))
                      .toList(),
                  onChanged: (val) => setState(() => _categoria = val!),
                ),
                const SizedBox(height: 16),
                TextFormField(
                  controller: _descController,
                  maxLines: 3,
                  decoration: const InputDecoration(labelText: 'Descrição', border: OutlineInputBorder()),
                ),
                const SizedBox(height: 16),
                TextFormField(
                  controller: _localController,
                  decoration: const InputDecoration(labelText: 'Local / Sala', border: OutlineInputBorder()),
                ),
                const SizedBox(height: 16),
                TextFormField(
                  controller: _horarioController,
                  decoration: const InputDecoration(labelText: 'Horário (ex: 15:00)', border: OutlineInputBorder()),
                ),
                const SizedBox(height: 16),
                TextFormField(
                  controller: _limiteController,
                  keyboardType: TextInputType.number,
                  decoration: const InputDecoration(labelText: 'Limite de Vagas', border: OutlineInputBorder()),
                  validator: (v) => (int.tryParse(v ?? '') == null || int.parse(v!) < 1) ? 'Mínimo 1 vaga' : null,
                ),
                const SizedBox(height: 16),
                TextFormField(
                  controller: _precoController,
                  keyboardType: const TextInputType.numberWithOptions(decimal: true),
                  decoration: const InputDecoration(
                    labelText: 'Preço (0.00 para Gratuito)',
                    border: OutlineInputBorder(),
                    prefixText: 'R\$ ',
                  ),
                  onChanged: (_) => setState(() {}),
                  validator: (v) {
                    final parsed = double.tryParse((v ?? '').replaceAll(',', '.'));
                    if (parsed == null || parsed < 0) return 'Valor inválido';
                    return null;
                  },
                ),
                if (_ehEventoPago) ...[
                  const SizedBox(height: 16),
                  TextFormField(
                    controller: _chavePixController,
                    decoration: const InputDecoration(
                      labelText: 'Chave PIX do Organizador *',
                      hintText: 'CPF, E-mail, Telefone ou Chave Aleatória',
                      prefixIcon: Icon(Icons.pix, color: Colors.tealAccent),
                      border: OutlineInputBorder(),
                    ),
                    validator: (v) {
                      if (_ehEventoPago && (v == null || v.trim().isEmpty)) {
                        return 'Informe sua chave PIX para eventos pagos';
                      }
                      return null;
                    },
                  ),
                ],
                const SizedBox(height: 24),
                ElevatedButton(
                  style: ElevatedButton.styleFrom(
                    backgroundColor: Colors.deepPurple,
                    minimumSize: const Size.fromHeight(50),
                  ),
                  onPressed: atracaoVM.carregando
                      ? null
                      : () async {
                          if (_formKey.currentState!.validate()) {
                            final precoVal = double.parse(_precoController.text.replaceAll(',', '.'));
                            final limiteVal = int.parse(_limiteController.text);
                            final usuarioId = authVM.usuarioAtual!.id;
                            final pixVal = precoVal > 0 ? _chavePixController.text.trim() : null;

                            bool ok;
                            if (editando) {
                              ok = await atracaoVM.editarAtracao(
                                atracaoId: widget.atracaoParaEditar!.id,
                                usuarioId: usuarioId,
                                titulo: _tituloController.text,
                                descricao: _descController.text,
                                categoria: _categoria,
                                localSala: _localController.text,
                                horario: _horarioController.text,
                                limiteVagas: limiteVal,
                                preco: precoVal,
                                chavePix: pixVal,
                              );
                            } else {
                              ok = await atracaoVM.criarAtracao(
                                titulo: _tituloController.text,
                                descricao: _descController.text,
                                categoria: _categoria,
                                localSala: _localController.text,
                                horario: _horarioController.text,
                                limiteVagas: limiteVal,
                                preco: precoVal,
                                chavePix: pixVal,
                                criadorId: usuarioId,
                              );
                            }

                            if (!context.mounted) return;
                            if (ok) {
                              Navigator.pop(context);
                            } else {
                              ScaffoldMessenger.of(context).showSnackBar(
                                SnackBar(content: Text(atracaoVM.erro ?? 'Erro ao salvar atração')),
                              );
                            }
                          }
                        },
                  child: atracaoVM.carregando
                      ? const CircularProgressIndicator(color: Colors.white)
                      : Text(
                          editando ? 'Salvar Alterações' : 'Cadastrar Atração',
                          style: const TextStyle(color: Colors.white),
                        ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}