CREATE DATABASE IF NOT EXISTS geekfest_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE geekfest_db;

CREATE TABLE IF NOT EXISTS usuarios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(120) NOT NULL,
    nickname_geek VARCHAR(60) NOT NULL DEFAULT 'GeekUser',
    email VARCHAR(150) NOT NULL UNIQUE,
    senha_hash VARCHAR(255) NOT NULL,
    codigo_recuperacao VARCHAR(20) NULL,
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS categorias (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(60) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS atracoes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    titulo VARCHAR(150) NOT NULL,
    descricao TEXT NOT NULL,
    categoria VARCHAR(60) NOT NULL,
    local_sala VARCHAR(120) NOT NULL,
    horario VARCHAR(20) NOT NULL,
    vagas_ocupadas INT NOT NULL DEFAULT 0,
    limite_vagas INT NOT NULL DEFAULT 30,
    preco DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    chave_pix VARCHAR(150) NULL,
    criador_id INT NOT NULL,
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_atracao_criador FOREIGN KEY (criador_id) REFERENCES usuarios(id)
);

CREATE TABLE IF NOT EXISTS inscricoes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    codigo_comprovante VARCHAR(40) NOT NULL UNIQUE,
    atracao_id INT NOT NULL,
    usuario_id INT NOT NULL,
    status VARCHAR(30) NOT NULL DEFAULT 'Confirmada',
    status_pagamento VARCHAR(40) NOT NULL DEFAULT 'Gratuito',
    valor_pago DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    data_inscricao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_inscricao_atracao FOREIGN KEY (atracao_id) REFERENCES atracoes(id) ON DELETE CASCADE,
    CONSTRAINT fk_inscricao_usuario FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE,
    CONSTRAINT uq_usuario_atracao UNIQUE (usuario_id, atracao_id)
);

INSERT IGNORE INTO categorias (nome) VALUES
('E-Sports'),
('Painéis'),
('Cosplay'),
('K-Pop');

INSERT IGNORE INTO usuarios (id, nome, nickname_geek, email, senha_hash) VALUES
(1, 'Ian Meneses', 'ian_mb', 'langeek@gmail.com', 'scrypt:32768:8:1$placeholder$replace_via_app_or_seed'),
(10, 'Lucas Andrade', 'RyuMainBR', 'lucas@email.com', 'scrypt:32768:8:1$placeholder$lucas'),
(11, 'Beatriz Lima', 'BiaCosplay', 'bia@email.com', 'scrypt:32768:8:1$placeholder$bia');

INSERT IGNORE INTO atracoes (id, titulo, descricao, categoria, local_sala, horario, vagas_ocupadas, limite_vagas, preco, chave_pix, criador_id) VALUES
(1, 'Campeonato Street Fighter 6 (Com Premiação)', 'Torneio eliminatório 1v1. Inscrição inclui kit do evento.', 'E-Sports', 'Arena Principal - Palco B', '14:00', 1, 32, 35.00, 'langeek@gmail.com', 1),
(2, 'Desfile Cosplay Tradicional', 'Apresentação individual no palco principal.', 'Cosplay', 'Auditório Central', '16:30', 1, 1, 0.00, NULL, 1),
(3, 'Masterclass: Desenvolvimento de Jogos', 'Workshop prático avançado com certificado.', 'Painéis', 'Sala Temática 02', '15:00', 0, 40, 50.00, 'langeek@gmail.com', 1),
(4, 'Random Play Dance K-Pop', 'Desafio aberto de coreografias.', 'K-Pop', 'Praça Geek', '18:00', 0, 60, 0.00, NULL, 1);

INSERT IGNORE INTO inscricoes (id, codigo_comprovante, atracao_id, usuario_id, status, status_pagamento, valor_pago) VALUES
(101, 'GF-2026-101', 1, 10, 'Confirmada', 'Aprovado (Pago)', 35.00),
(102, 'GF-2026-102', 2, 11, 'Confirmada', 'Gratuito', 0.00);