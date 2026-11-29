import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../viewmodels/atracao_viewmodel.dart';
import '../viewmodels/auth_viewmodel.dart';
import 'atracao_detalhe_view.dart';
import 'atracao_form_view.dart';
import 'perfil_view.dart';

class HomeView extends StatefulWidget {
  const HomeView({super.key});

  @override
  State<HomeView> createState() => _HomeViewState();
}

class _HomeViewState extends State<HomeView> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      final authVM = Provider.of<AuthViewModel>(context, listen: false);
      final atracaoVM = Provider.of<AtracaoViewModel>(context, listen: false);
      atracaoVM.carregarAtracoes();
      if (authVM.usuarioAtual != null) {
        atracaoVM.carregarInscricoesUsuario(authVM.usuarioAtual!.id);
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    final atracaoVM = Provider.of<AtracaoViewModel>(context);

    return Scaffold(
      appBar: AppBar(
        title: const Text('GeekFest - Atrações'),
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: () => atracaoVM.carregarAtracoes(),
          ),
          IconButton(
            icon: const Icon(Icons.person),
            onPressed: () => Navigator.push(context, MaterialPageRoute(builder: (_) => const PerfilView())),
          ),
        ],
      ),
      body: Column(
        children: [
          SizedBox(
            height: 60,
            child: ListView.builder(
              scrollDirection: Axis.horizontal,
              itemCount: atracaoVM.categorias.length,
              itemBuilder: (context, index) {
                final cat = atracaoVM.categorias[index];
                final selecionada = cat == atracaoVM.categoriaSelecionada;
                return Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 4.0, vertical: 8.0),
                  child: ChoiceChip(
                    label: Text(cat),
                    selected: selecionada,
                    onSelected: (_) => atracaoVM.carregarAtracoes(categoria: cat),
                  ),
                );
              },
            ),
          ),
          if (atracaoVM.erro != null)
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 4),
              child: Text(atracaoVM.erro!, style: const TextStyle(color: Colors.redAccent)),
            ),
          Expanded(
            child: atracaoVM.carregando && atracaoVM.atracoesFiltradas.isEmpty
                ? const Center(child: CircularProgressIndicator())
                : atracaoVM.atracoesFiltradas.isEmpty
                    ? const Center(child: Text('Nenhuma atração encontrada.'))
                    : ListView.builder(
                        itemCount: atracaoVM.atracoesFiltradas.length,
                        itemBuilder: (context, index) {
                          final atracao = atracaoVM.atracoesFiltradas[index];

                          return Card(
                            margin: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                            child: ListTile(
                              title: Text(
                                atracao.titulo,
                                maxLines: 2,
                                overflow: TextOverflow.ellipsis,
                                style: const TextStyle(fontWeight: FontWeight.bold),
                              ),
                              subtitle: Text(
                                '${atracao.categoria} • ${atracao.localSala}\n'
                                'Horário: ${atracao.horario} | ${atracao.ehGratuito ? "Grátis" : "R\$ ${atracao.preco.toStringAsFixed(2)}"}',
                                maxLines: 2,
                                overflow: TextOverflow.ellipsis,
                              ),
                              isThreeLine: true,
                              trailing: Chip(
                                label: Text('${atracao.vagasOcupadas}/${atracao.limiteVagas}'),
                                backgroundColor: atracao.estaLotada ? Colors.red.shade900 : Colors.green.shade900,
                              ),
                              onTap: () => Navigator.push(
                                context,
                                MaterialPageRoute(builder: (_) => AtracaoDetalheView(atracaoId: atracao.id)),
                              ),
                            ),
                          );
                        },
                      ),
          ),
        ],
      ),
      floatingActionButton: FloatingActionButton(
        backgroundColor: Colors.deepPurpleAccent,
        child: const Icon(Icons.add, color: Colors.white),
        onPressed: () => Navigator.push(context, MaterialPageRoute(builder: (_) => const AtracaoFormView())),
      ),
    );
  }
}