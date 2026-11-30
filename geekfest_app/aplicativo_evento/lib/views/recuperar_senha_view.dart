import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../viewmodels/auth_viewmodel.dart';

class RecuperarSenhaView extends StatefulWidget {
  const RecuperarSenhaView({super.key});

  @override
  State<RecuperarSenhaView> createState() => _RecuperarSenhaViewState();
}

class _RecuperarSenhaViewState extends State<RecuperarSenhaView> {
  final _emailController = TextEditingController();
  String? _mensagemSucesso;

  @override
  void dispose() {
    _emailController.dispose();
    super.dispose();
  }

  Future<void> _enviarRecuperacao(AuthViewModel authVM) async {
    if (authVM.carregando) return;
    final msg = await authVM.recuperarSenha(_emailController.text);
    if (!context.mounted) return;
    if (msg != null) {
      setState(() => _mensagemSucesso = msg);
    } else {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text(authVM.erro ?? 'Falha ao enviar recuperação')),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    final authVM = Provider.of<AuthViewModel>(context);

    return Scaffold(
      appBar: AppBar(title: const Text('Recuperar Senha')),
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(24.0),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              const Icon(Icons.lock_reset, size: 64, color: Colors.deepPurpleAccent),
              const SizedBox(height: 16),
              const Text('Informe seu e-mail para receber as instruções.', textAlign: TextAlign.center),
              const SizedBox(height: 24),
              TextField(
                controller: _emailController,
                keyboardType: TextInputType.emailAddress,
                textInputAction: TextInputAction.send,
                decoration: const InputDecoration(labelText: 'E-mail', border: OutlineInputBorder()),
                onSubmitted: (_) => _enviarRecuperacao(authVM),
              ),
              const SizedBox(height: 24),
              ElevatedButton(
                style: ElevatedButton.styleFrom(
                  backgroundColor: Colors.deepPurple,
                  minimumSize: const Size.fromHeight(50),
                ),
                onPressed: authVM.carregando ? null : () => _enviarRecuperacao(authVM),
                child: authVM.carregando
                    ? const CircularProgressIndicator(color: Colors.white)
                    : const Text('Enviar Instruções', style: TextStyle(color: Colors.white)),
              ),
              if (_mensagemSucesso != null) ...[
                const SizedBox(height: 20),
                Text(
                  _mensagemSucesso!,
                  textAlign: TextAlign.center,
                  style: const TextStyle(color: Colors.greenAccent, fontWeight: FontWeight.bold),
                ),
              ],
            ],
          ),
        ),
      ),
    );
  }
}