import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'viewmodels/atracao_viewmodel.dart';
import 'viewmodels/auth_viewmodel.dart';
import 'views/home_view.dart';
import 'views/login_view.dart';

void main() {
  runApp(
    MultiProvider(
      providers: [
        ChangeNotifierProvider(create: (_) => AuthViewModel()),
        ChangeNotifierProvider(create: (_) => AtracaoViewModel()),
      ],
      child: const GeekFestApp(),
    ),
  );
}

class GeekFestApp extends StatelessWidget {
  const GeekFestApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'GeekFest 2026',
      debugShowCheckedModeBanner: false,
      theme: ThemeData.dark().copyWith(
        colorScheme: ColorScheme.fromSeed(
          seedColor: Colors.deepPurple,
          brightness: Brightness.dark,
        ),
      ),
      home: Consumer<AuthViewModel>(
        builder: (context, authVM, _) {
          return authVM.estaAutenticado ? const HomeView() : const LoginView();
        },
      ),
    );
  }
}