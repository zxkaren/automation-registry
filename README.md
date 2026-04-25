# RPA Registry

Atenção: As instruções abaixo permitem subir o projeto localmente em poucos passos.

Contextualização: O Automation Registry é um sistema web para registro, acompanhamento e mensuração de automações (RPA), com foco em cálculo de ganho operacional e geração de relatórios. A intenção é proporcionar para o time de RPA developers um sistema web para gestão das automações podendo fazer melhores reportes para seus stakeholders.

---

## Como executar o projeto

### Pré-requisitos

- Docker Desktop instalado e em execução

### Passos

1. Clone o repositório:

```bash
git clone https://github.com/zxkaren/automation-registry.git
cd automation-registry
```
2. Crie o arquivo de ambiente:
```bash
cp .env.example .env
```
3. Suba os containers:
```bash
docker compose up --build
```
4. Acesse no navegador:
```bash
http://localhost:5000
```
## Estrutura do projeto
- main.py → inicialização da aplicação
- services/ → regras de negócio
- jobs/ → agendamentos (APScheduler)
- database/init/ → scripts de criação e carga inicial do banco

## Funcionalidades
* Cadastro de automações (CRUD completo)
* Versionamento de registros (histórico por ID)
* Cálculo automático de:

  * Horas antes vs. depois
  * Horas economizadas
  * Percentual de ganho
* Dashboard com indicadores:

  * Total de RPAs registrados
  * RPAs ativos
  * Total de horas economizadas
  * Horas restantes para atingir a meta
* Filtros e ordenação dinâmica
* Interface web amigável
* Banco de dados relacional (MySQL)
* Geração automática de relatórios semanais (estrutura preparada)

## Observações
- O banco é criado automaticamente ao subir o Docker
- Dados de exemplo são carregados automaticamente

---

## Mais detalhes sobre o projeto

O **RPA Registry** é uma aplicação desenvolvida em Python (Flask) + Jinja Templates que permite registrar automações implementadas em uma organização, mensurar o impacto em horas economizadas e acompanhar indicadores estratégicos de eficiência operacional.

O sistema funciona como uma "certidão de nascimento" de cada automação, mantendo histórico completo de alterações e possibilitando análises ao longo do tempo.

---

## Regras de negócio

O sistema utiliza a seguinte lógica para cálculo de ganho:

* `horas_antes_total = horas_antes × pessoas × frequência`
* `horas_agora_total = horas_agora × pessoas × frequência`
* `economia = horas_antes_total - horas_agora_total`
* `percentual = (economia / horas_antes_total) × 100`

Todos os parâmetros podem ser ajustados via `.env`.

---

## Arquitetura do projeto

O projeto foi estruturado seguindo boas práticas de separação de responsabilidades:

```
automation-registry/
├── database/
│   └── init/
│       ├── 01_schema.sql
│       └── 02_sample_data.sql
├── jobs/
├── services/
├── static/
├── templates/
├── utils/
├── Dockerfile
├── docker-compose.yml
├── main.py
├── requirements.txt
└── .env.example
```

---

## Tecnologias utilizadas

* Python
* Flask
* MySQL
* Docker
* Docker Compose
* APScheduler
* python-decouple
* HTML + CSS (Jinja Templates)

---

## Estrutura de Dados

O sistema utiliza duas tabelas principais:

### projects

Armazena o identificador do projeto:

- id
- project_uuid
- created_at

### project_versions

Armazena o histórico completo das versões:

- project_id
- project_name
- client_name
- technologies
- status
- hours_before
- hours_now
- people_count
- monthly_frequency
- production_start_date
- hours_before_total
- hours_now_total
- saved_hours_total
- saved_hours_percentage
- registered_by
- registered_at
- action_type

## Scheduler

O projeto utiliza APScheduler para execução de rotinas programadas.

Configuração via `.env`:

- Dia da semana
- Horário de execução
- Timezone

## Segurança
- O arquivo .env não é versionado
- Utilize o .env.example como base de configuração
- Nunca exponha credenciais reais em repositórios públicos

---

## Evoluções futuras
- Autenticação de usuários
- API REST
- Deploy em nuvem
- Dashboard analítico (Power BI / API)
- Camada de autorização por perfil

### Autora

Desenvolvido por zxkaren