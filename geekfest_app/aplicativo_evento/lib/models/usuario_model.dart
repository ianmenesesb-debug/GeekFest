class Usuario {
  final int id;
  final String nome;
  final String nicknameGeek;
  final String email;

  Usuario({
    required this.id,
    required this.nome,
    required this.nicknameGeek,
    required this.email,
  });

  factory Usuario.fromJson(Map<String, dynamic> json) {
    return Usuario(
      id: json['id'] as int,
      nome: (json['nome'] ?? '').toString(),
      nicknameGeek: (json['nickname_geek'] ?? 'GeekUser').toString(),
      email: (json['email'] ?? '').toString(),
    );
  }
}