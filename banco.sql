-- Banco de dados da clínica veterinária PetCare
-- Execute este script inteiro para criar (ou recriar do zero) o banco com os dados de exemplo.

DROP DATABASE IF EXISTS petcare;
CREATE DATABASE petcare CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE petcare;

CREATE TABLE tutores (
    id       INT AUTO_INCREMENT PRIMARY KEY,
    nome     VARCHAR(100) NOT NULL,
    telefone VARCHAR(20)  NOT NULL,
    email    VARCHAR(150) NOT NULL,
    CONSTRAINT uq_tutores_email UNIQUE (email)
) ENGINE=InnoDB;

CREATE TABLE pets (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    nome            VARCHAR(60)  NOT NULL,
    especie         ENUM('cachorro', 'gato', 'ave', 'roedor', 'outro') NOT NULL,
    raca            VARCHAR(60)  NULL,
    data_nascimento DATE         NOT NULL,
    peso_kg         DECIMAL(5,2) NOT NULL,
    tutor_id        INT          NOT NULL,
    CONSTRAINT ck_pets_peso CHECK (peso_kg > 0 AND peso_kg <= 200),
    -- Regra de exclusão: um tutor com pets cadastrados NÃO pode ser excluído (RESTRICT -> erro 1451 -> 409)
    CONSTRAINT fk_pets_tutor FOREIGN KEY (tutor_id) REFERENCES tutores (id)
        ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE TABLE usuarios (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    nome       VARCHAR(100) NOT NULL,
    email      VARCHAR(150) NOT NULL,
    senha_hash VARCHAR(255) NOT NULL,
    CONSTRAINT uq_usuarios_email UNIQUE (email)
) ENGINE=InnoDB;

CREATE TABLE tokens (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    usuario_id INT      NOT NULL,
    token      CHAR(64) NOT NULL,
    expira_em  DATETIME NOT NULL,
    CONSTRAINT uq_tokens_token UNIQUE (token),
    CONSTRAINT fk_tokens_usuario FOREIGN KEY (usuario_id) REFERENCES usuarios (id)
        ON DELETE CASCADE
) ENGINE=InnoDB;

-- Dados de exemplo ---------------------------------------------------------

INSERT INTO tutores (nome, telefone, email) VALUES
    ('Ana Souza',       '(61) 99111-1111', 'ana.souza@email.com'),
    ('Bruno Lima',      '(61) 99222-2222', 'bruno.lima@email.com'),
    ('Carla Mendes',    '(61) 99333-3333', 'carla.mendes@email.com'),
    ('Diego Ferreira',  '(61) 99444-4444', 'diego.ferreira@email.com'),
    ('Elisa Rocha',     '(61) 99555-5555', 'elisa.rocha@email.com'),
    ('Fábio Santos',    '(61) 99666-6666', 'fabio.santos@email.com');

INSERT INTO pets (nome, especie, raca, data_nascimento, peso_kg, tutor_id) VALUES
    ('Rex',      'cachorro', 'Labrador',          '2019-03-15', 32.50, 1),
    ('Mimi',     'gato',     'Siamês',            '2020-07-22',  4.20, 1),
    ('Thor',     'cachorro', 'Pastor Alemão',     '2018-11-02', 38.00, 2),
    ('Loro',     'ave',      'Papagaio-verdadeiro','2015-05-10', 0.45, 2),
    ('Nina',     'gato',     NULL,                '2021-01-30',  3.80, 3),
    ('Pipoca',   'roedor',   'Hamster Sírio',     '2024-02-14',  0.15, 3),
    ('Bolt',     'cachorro', 'Vira-lata',         '2022-09-09', 12.30, 4),
    ('Frajola',  'gato',     'Persa',             '2017-12-25',  5.10, 4),
    ('Kiwi',     'ave',      'Calopsita',         '2023-04-18',  0.09, 5),
    ('Tartaruga','outro',    'Jabuti',            '2010-06-01',  2.70, 5),
    ('Luna',     'cachorro', 'Shih-tzu',          '2021-08-05',  6.40, 5);
-- O tutor 6 (Fábio Santos) não tem pets: serve para testar a exclusão com sucesso.

-- Usuário de teste: admin@petcare.com / petcare123 (hash gerado com bcrypt)
INSERT INTO usuarios (nome, email, senha_hash) VALUES
    ('Administrador', 'admin@petcare.com', '$2b$12$OIrrqglrLd8DYcfDclm5IeQjBX4p1S9N2HzW036OHdosCjBdSYPje');
