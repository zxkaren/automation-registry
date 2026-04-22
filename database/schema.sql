-- Criação do banco
CREATE DATABASE IF NOT EXISTS automation_registry;
USE automation_registry;

-- Tabela de projetos
CREATE TABLE projects (
    id INT AUTO_INCREMENT PRIMARY KEY,
    project_uuid VARCHAR(36) NOT NULL UNIQUE,
    created_at DATETIME NOT NULL
);

-- Tabela de versões dos projetos
CREATE TABLE project_versions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    project_id INT NOT NULL,

    project_name VARCHAR(255),
    client_name VARCHAR(255),
    technologies TEXT,
    status VARCHAR(50),

    hours_before DECIMAL(10,2),
    hours_now DECIMAL(10,2),
    people_count INT,
    monthly_frequency INT,

    production_start_date DATE,

    hours_before_total DECIMAL(10,2),
    hours_now_total DECIMAL(10,2),
    saved_hours_total DECIMAL(10,2),
    saved_hours_percentage DECIMAL(10,2),

    registered_by VARCHAR(255),
    registered_at DATETIME,
    action_type VARCHAR(50),

    FOREIGN KEY (project_id) REFERENCES projects(id)
);