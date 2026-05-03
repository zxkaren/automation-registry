# RPA Registry

O **RPA Registry** é um sistema web para registro, acompanhamento e mensuração de automações RPA, com foco em cálculo de ganho operacional, histórico de alterações, indicadores gerenciais e exposição de dados por API REST.

A aplicação foi desenvolvida para apoiar times de automação na gestão de seus projetos, permitindo melhor rastreabilidade, versionamento e geração de informações para reportes a stakeholders.

---

## Como executar o projeto

### Pré-requisitos

- Docker Desktop instalado e em execução
- Git instalado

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

3. Ajuste as variáveis do `.env`, se necessário.

4. Suba os containers:

```bash
docker compose up --build
```

5. Acesse a aplicação web no navegador:

```bash
http://localhost:5000
```

6. Teste a API REST:

```bash
http://localhost:5000/api/v1/health
```

---

## Funcionalidades

- Cadastro de automações
- Consulta de automações
- Edição com versionamento
- Inativação lógica de registros
- Histórico por identificador lógico do projeto
- Cálculo automático de ganho operacional
- Dashboard com indicadores
- Filtros e ordenação dinâmica na interface web
- API REST v1 com autenticação por token
- Paginação e filtros em endpoints de consulta
- Exemplos JSON para testes manuais da API
- Banco de dados relacional com MySQL
- Execução local com Docker e Docker Compose
- Estrutura preparada para relatórios semanais com APScheduler

---

## Indicadores calculados

O sistema calcula automaticamente:

- Horas antes da automação
- Horas após a automação
- Horas totais antes
- Horas totais após
- Horas economizadas
- Percentual de ganho operacional

A regra principal é:

```text
horas_antes_total = horas_antes × pessoas × frequência
horas_agora_total = horas_agora × pessoas × frequência
economia = horas_antes_total - horas_agora_total
percentual = (economia / horas_antes_total) × 100
```

Todos os multiplicadores podem ser ajustados via `.env`.

---

## Dashboard

A tela inicial apresenta indicadores como:

- Total de RPAs registrados
- Total de RPAs ativos
- Total de horas economizadas
- Horas restantes para atingir a meta anual

A meta anual também pode ser configurada no `.env`.

---

## API REST v1

O projeto possui uma API REST para permitir integração com outros sistemas, scripts Python, Power BI, Power Automate ou ferramentas externas.

Base URL local:

```http
http://localhost:5000/api/v1
```

### Endpoints disponíveis

| Método | Endpoint | Descrição | Autenticação |
|---|---|---|---|
| GET | `/health` | Verifica se a API está ativa | Não |
| GET | `/projects` | Lista projetos cadastrados | Sim |
| GET | `/projects/<project_id>` | Consulta um projeto por ID | Sim |
| POST | `/projects` | Cria um novo projeto | Sim |
| PATCH | `/projects/<project_id>` | Atualiza parcialmente um projeto | Sim |
| DELETE | `/projects/<project_id>` | Inativa logicamente um projeto | Sim |

---

## Autenticação da API

Os endpoints protegidos exigem o envio de um token no header da requisição.

Exemplo:

```http
Authorization: Bearer seu_token_aqui
```

O token deve ser configurado no arquivo `.env`:

```env
API_TOKEN=seu_token_aqui
```

No `.env.example`, o valor deve permanecer genérico:

```env
API_TOKEN=CHANGE_ME_GENERATE_A_STRONG_TOKEN
```

O arquivo `.env` não deve ser versionado.

---

## Exemplos de uso da API

A pasta `api_examples/` contém payloads JSON para testes manuais da API.

Arquivos disponíveis:

```text
api_examples/
├── README.md
├── create_project_payload.json
├── update_project_payload.json
└── delete_project_payload.json
```

Esses arquivos podem ser usados com `curl`, Postman, Insomnia ou outras ferramentas de consumo de API.

### Criar projeto via API

```bash
API_TOKEN_VALUE=$(grep '^API_TOKEN=' .env | cut -d '=' -f2-)

curl -i -X POST "http://127.0.0.1:5000/api/v1/projects" \
  -H "Authorization: Bearer $API_TOKEN_VALUE" \
  -H "Content-Type: application/json; charset=utf-8" \
  --data-binary @api_examples/create_project_payload.json
```

### Atualizar projeto via API

```bash
PROJECT_ID="informe_o_project_id"

curl -i -X PATCH "http://127.0.0.1:5000/api/v1/projects/$PROJECT_ID" \
  -H "Authorization: Bearer $API_TOKEN_VALUE" \
  -H "Content-Type: application/json; charset=utf-8" \
  --data-binary @api_examples/update_project_payload.json
```

### Inativar projeto via API

```bash
PROJECT_ID="informe_o_project_id"

curl -i -X DELETE "http://127.0.0.1:5000/api/v1/projects/$PROJECT_ID" \
  -H "Authorization: Bearer $API_TOKEN_VALUE" \
  -H "Content-Type: application/json; charset=utf-8" \
  --data-binary @api_examples/delete_project_payload.json
```

---

## Paginação da API

O endpoint de listagem aceita paginação:

```http
GET /api/v1/projects?page=1&limit=20
```

Exemplo:

```bash
curl -i -H "Authorization: Bearer $API_TOKEN_VALUE" \
  "http://127.0.0.1:5000/api/v1/projects?page=1&limit=2"
```

A resposta inclui metadados de paginação:

```json
{
  "pagination": {
    "page": 1,
    "limit": 2,
    "total_items": 5,
    "total_pages": 3,
    "returned_items": 2
  }
}
```

---

## Filtros da API

O endpoint de listagem também aceita filtros controlados:

```http
GET /api/v1/projects?status=ativo
GET /api/v1/projects?client_name=juridico
GET /api/v1/projects?technology=python
```

Os filtros textuais ignoram diferenças entre maiúsculas, minúsculas e acentos.

Exemplo:

```text
operacoes
Operações
OPERACOES
```

Todos podem retornar registros compatíveis.

Também é possível combinar filtros com paginação:

```http
GET /api/v1/projects?status=ativo&technology=python&page=1&limit=10
```

---

## Estrutura do projeto

```text
automation-registry/
├── api/                                      # Camada da API REST v1
│   ├── __init__.py                           # Inicializa a pasta api como pacote Python
│   ├── auth.py                               # Valida autenticação via Bearer Token
│   ├── filters.py                            # Aplica filtros controlados na listagem da API
│   ├── pagination.py                         # Controla paginação dos retornos da API
│   ├── responses.py                          # Padroniza respostas JSON de sucesso e erro
│   ├── routes.py                             # Define os endpoints REST da aplicação
│   └── schemas.py                            # Valida e normaliza payloads recebidos pela API
├── api_examples/                             # Exemplos de payloads JSON para testes manuais
│   ├── README.md                             # Documenta o uso dos exemplos da API
│   ├── create_project_payload.json           # Exemplo de payload para POST /projects
│   ├── update_project_payload.json           # Exemplo de payload para PATCH /projects/<project_id>
│   └── delete_project_payload.json           # Exemplo de payload para DELETE /projects/<project_id>
├── database/                                 # Scripts de banco de dados
│   └── init/                                 # Scripts executados na inicialização do container MySQL
│       ├── 01_schema.sql                     # Cria a estrutura das tabelas
│       └── 02_sample_data.sql                # Insere dados iniciais para testes locais
├── data/                                     # Diretório de dados gerados pela aplicação
│   └── reports/                              # Armazena relatórios gerados pelas rotinas agendadas
├── jobs/                                     # Orquestração de tarefas agendadas
│   ├── __init__.py                           # Inicializa e configura o scheduler
│   └── weekly_report.py                      # Estrutura de geração de relatório semanal
├── services/                                 # Camada de serviços e persistência
│   ├── __init__.py                           # Inicializa a pasta services como pacote Python
│   ├── csv_service.py                        # Serviço legado/auxiliar para operações com CSV
│   ├── db_service.py                         # Centraliza operações com MySQL
│   └── report_service.py                     # Serviço responsável pela estrutura de relatórios
├── static/                                   # Arquivos estáticos da interface web
│   └── images/                               # Imagens utilizadas na aplicação
├── templates/                                # Templates HTML renderizados pelo Flask
│   ├── base.html                             # Estrutura base da interface web
│   ├── details.html                          # Tela de detalhes do projeto
│   ├── form.html                             # Formulário de criação e edição
│   └── index.html                            # Dashboard e listagem de projetos
├── utils/                                    # Funções utilitárias reutilizáveis
│   ├── __init__.py                           # Inicializa a pasta utils como pacote Python
│   └── calculation.py                        # Calcula horas totais, economia e percentual de ganho
├── .dockerignore                             # Define arquivos ignorados no build Docker
├── .env.example                              # Modelo de variáveis de ambiente sem segredos reais
├── .gitignore                                # Define arquivos ignorados pelo Git
├── Dockerfile                                # Define a imagem da aplicação Flask
├── docker-compose.yml                        # Orquestra containers da aplicação e do MySQL
├── main.py                                   # Inicializa Flask, registra rotas web e API, e executa o app
├── migrate_csv_to_mysql.py                   # Script auxiliar de migração de CSV para MySQL
├── README.md                                 # Documentação principal do projeto
├── requirements.txt                          # Dependências Python do projeto
└── test_db_connection.py                     # Script auxiliar para validar conexão com o banco
```

---

## Principais responsabilidades

- `main.py`: inicialização da aplicação Flask, registro da API e configuração global do JSON.
- `api/`: camada REST com rotas, autenticação, validações, filtros, paginação e respostas padronizadas.
- `api_examples/`: exemplos de payloads JSON para testes manuais da API.
- `services/`: camada responsável pelo acesso aos dados e operações com MySQL.
- `utils/`: cálculos de ganho operacional e transformação de payloads.
- `jobs/`: rotinas agendadas com APScheduler.
- `database/init/`: scripts de criação e carga inicial do banco.
- `templates/`: páginas HTML renderizadas pelo Flask.
- `static/`: imagens e arquivos estáticos da interface web.

---

## Estrutura de dados

O sistema utiliza duas tabelas principais.

### projects

Armazena o identificador lógico do projeto.

Campos principais:

- id
- project_uuid
- created_at

### project_versions

Armazena o histórico completo das versões.

Campos principais:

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

---

## Versionamento dos registros

O sistema mantém histórico das alterações realizadas nos projetos.

Ao editar ou inativar um projeto, o registro original não é substituído diretamente. Uma nova versão é criada em `project_versions`, preservando o mesmo identificador lógico.

Isso permite rastrear:

- Quem registrou a alteração
- Quando a alteração foi feita
- Qual ação foi realizada
- Qual era o estado do projeto em cada versão

---

## Inativação lógica

A exclusão de projetos é lógica.

Isso significa que o projeto não é apagado fisicamente do banco. Em vez disso, uma nova versão é registrada com:

```text
status = inativo
action_type = inactivated
```

Essa decisão preserva histórico, auditoria e rastreabilidade.

---

## Scheduler

O projeto utiliza APScheduler para execução de rotinas programadas.

Configurações disponíveis via `.env`:

- Dia da semana
- Horário de execução
- Timezone

---

## Segurança

- O arquivo `.env` não é versionado
- O arquivo `.env.example` deve conter apenas valores genéricos
- O `API_TOKEN` real deve ficar apenas no `.env`
- As rotas protegidas exigem autenticação via Bearer Token
- O Docker Compose publica a aplicação e o banco apenas em `127.0.0.1`
- O MySQL não deve ser exposto publicamente
- Senhas, tokens e chaves reais não devem ser enviados ao GitHub
- Os payloads da pasta `api_examples/` não devem conter credenciais reais

---

## Tecnologias utilizadas

- Python
- Flask
- MySQL
- Docker
- Docker Compose
- APScheduler
- python-decouple
- Jinja Templates
- HTML
- CSS

---

## Padrões e recursos técnicos

- API REST v1
- Autenticação via Bearer Token
- Endpoints versionados com `/api/v1`
- Respostas JSON padronizadas
- Códigos HTTP coerentes com a operação
- Validação de payloads
- Normalização de dados recebidos
- Paginação em endpoints de listagem
- Filtros controlados
- Filtros textuais tolerantes a acentos
- Inativação lógica de registros
- Versionamento histórico por projeto
- Separação de responsabilidades por módulos
- Configuração via variáveis de ambiente
- Execução local com containers

---

## Evoluções futuras

- Autenticação de usuários na interface web
- Controle de autorização por perfil
- Documentação OpenAPI/Swagger
- Testes automatizados
- Dashboard analítico externo
- Integração com Power BI
- Deploy em ambiente controlado

---

## Autora

Desenvolvido por zxkaren.