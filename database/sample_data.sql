-- Usar banco correto
USE automation_registry;

-- Inserindo projetos

INSERT INTO projects (project_uuid, created_at)
VALUES
(UUID(), NOW()),
(UUID(), NOW());


-- Inserindo versões

-- Projeto 1
INSERT INTO project_versions (
    project_id,
    project_name,
    client_name,
    technologies,
    status,
    hours_before,
    hours_now,
    people_count,
    monthly_frequency,
    production_start_date,
    hours_before_total,
    hours_now_total,
    saved_hours_total,
    saved_hours_percentage,
    registered_by,
    registered_at,
    action_type
)
VALUES
(
    1,
    'Projeto 1 - Automação Financeira',
    'Financeiro',
    'python, power automate',
    'ativo',
    10,
    2,
    5,
    21,
    '2026-01-01',
    210,
    42,
    168,
    80,
    'zxkaren',
    NOW(),
    'created'
);

-- Projeto 2
INSERT INTO project_versions (
    project_id,
    project_name,
    client_name,
    technologies,
    status,
    hours_before,
    hours_now,
    people_count,
    monthly_frequency,
    production_start_date,
    hours_before_total,
    hours_now_total,
    saved_hours_total,
    saved_hours_percentage,
    registered_by,
    registered_at,
    action_type
)
VALUES
(
    2,
    'Projeto 2 - Automação Jurídica',
    'Jurídico',
    'python',
    'ativo',
    8,
    1,
    3,
    15,
    '2026-02-01',
    120,
    15,
    105,
    87.5,
    'zxkaren',
    NOW(),
    'created'
);


-- Simulando atualização (histórico)
INSERT INTO project_versions (
    project_id,
    project_name,
    client_name,
    technologies,
    status,
    hours_before,
    hours_now,
    people_count,
    monthly_frequency,
    production_start_date,
    hours_before_total,
    hours_now_total,
    saved_hours_total,
    saved_hours_percentage,
    registered_by,
    registered_at,
    action_type
)
VALUES
(
    1,
    'Projeto 1 - Automação Financeira',
    'Financeiro',
    'python, power automate',
    'inativo',
    10,
    2,
    5,
    21,
    '2026-01-01',
    210,
    42,
    168,
    80,
    'zxkaren',
    NOW(),
    'updated'
);