CREATE DATABASE IF NOT EXISTS sige_db;
USE sige_db;

CREATE TABLE IF NOT EXISTS usuarios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    rol ENUM('admin', 'maestro') NOT NULL
);

CREATE TABLE IF NOT EXISTS laboratorios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(150) NOT NULL
);

CREATE TABLE IF NOT EXISTS objetos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    laboratorio_id INT NOT NULL,
    nombre VARCHAR(150) NOT NULL,
    cantidad_total INT NOT NULL,
    cantidad_disponible INT NOT NULL,
    FOREIGN KEY (laboratorio_id) REFERENCES laboratorios(id)
);

CREATE TABLE IF NOT EXISTS reservas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    laboratorio_id INT NOT NULL,
    maestro VARCHAR(100) NOT NULL,
    fecha DATE NOT NULL,
    horario VARCHAR(50) NOT NULL,
    FOREIGN KEY (laboratorio_id) REFERENCES laboratorios(id)
);

CREATE TABLE IF NOT EXISTS asignaciones (
    id INT AUTO_INCREMENT PRIMARY KEY,
    reserva_id INT NOT NULL,
    alumno VARCHAR(150) NOT NULL,
    objeto_nombre VARCHAR(150) NOT NULL,
    FOREIGN KEY (reserva_id) REFERENCES reservas(id)
);

-- Usuario admin por defecto
INSERT IGNORE INTO usuarios (username, password, rol) VALUES ('tester', 'developer', 'admin');
