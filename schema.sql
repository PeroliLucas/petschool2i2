CREATE DATABASE IF NOT EXISTS aula_rest
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE aula_rest;

CREATE TABLE IF NOT EXISTS tutores (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    telefone VARCHAR(20) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS pets (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    especie VARCHAR(50) NOT NULL,
    raca VARCHAR(80),
    idade INT NOT NULL,
    tutor_id INT NOT NULL,
    CONSTRAINT chk_pets_idade CHECK (idade >= 0),
    CONSTRAINT fk_pets_tutores
        FOREIGN KEY (tutor_id) REFERENCES tutores(id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
) ENGINE=InnoDB;
