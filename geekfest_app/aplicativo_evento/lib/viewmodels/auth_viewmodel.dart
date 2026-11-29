import 'package:flutter/material.dart';
import '../models/usuario_model.dart';
import '../services/api_service.dart';

class AuthViewModel extends ChangeNotifier {
  Usuario? _usuarioAtual;
  bool _carregando = false;
  String? _erro;

  Usuario? get usuarioAtual => _usuarioAtual;
  bool get estaAutenticado => _usuarioAtual != null;
  bool get carregando => _carregando;
  String? get erro => _erro;

  Future<bool> login(String email, String senha) async {
    _carregando = true;
    _erro = null;
    notifyListeners();
    try {
      _usuarioAtual = await ApiService.login(email.trim(), senha);
      return true;
    } catch (e) {
      _erro = e.toString();
      return false;
    } finally {
      _carregando = false;
      notifyListeners();
    }
  }

  Future<bool> cadastrar(String nome, String nickname, String email, String senha) async {
    _carregando = true;
    _erro = null;
    notifyListeners();
    try {
      _usuarioAtual = await ApiService.cadastrar(
        nome: nome.trim(),
        nicknameGeek: nickname.trim().isEmpty ? 'GeekUser' : nickname.trim(),
        email: email.trim(),
        senha: senha,
      );
      return true;
    } catch (e) {
      _erro = e.toString();
      return false;
    } finally {
      _carregando = false;
      notifyListeners();
    }
  }

  Future<String?> recuperarSenha(String email) async {
    _carregando = true;
    _erro = null;
    notifyListeners();
    try {
      return await ApiService.recuperarSenha(email.trim());
    } catch (e) {
      _erro = e.toString();
      return null;
    } finally {
      _carregando = false;
      notifyListeners();
    }
  }

  Future<void> logout() async {
    try {
      await ApiService.logout();
    } catch (_) {}
    _usuarioAtual = null;
    _erro = null;
    notifyListeners();
  }
}