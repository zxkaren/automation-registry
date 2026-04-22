# RPA Registry

Sistema web para registro, acompanhamento e mensuração de automações (RPA), com foco em cálculo de ganho operacional e geração de relatórios. A intenção é proporcionar para o time de RPA developers um sistema web para gestão das automações podendo fazer melhores reportes para seus stakeholders.

---

## Sobre o projeto

O **RPA Registry** é uma aplicação desenvolvida em Python e HTML que permite registrar automações implementadas em uma organização, mensurar o impacto em horas economizadas e acompanhar indicadores estratégicos de eficiência operacional.

O sistema funciona como uma "certidão de nascimento" de cada automação, mantendo histórico completo de alterações e possibilitando análises ao longo do tempo.

---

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
│
├── database/ # Scripts de criação do banco e carga inicial de dados
│ ├── schema.sql # Estrutura das tabelas (DDL)
│ └── sample_data.sql # Dados de exemplo para testes
│
├── jobs/ # Orquestração e agendamentos (APScheduler)
├── services/ # Regras de negócio e acesso ao banco de dados (CRUD)
├── utils/ # Funções auxiliares e cálculos de métricas
├── templates/ # Interface web (HTML + Jinja2)
├── static/ # Arquivos estáticos (imagens, CSS)
│
├── main.py # Ponto de entrada da aplicação Flask
├── .env # Variáveis de ambiente (não versionado)
├── .env.example # Exemplo de configuração
├── requirements.txt # Dependências do projeto
└── README.md
```

---

## Tecnologias utilizadas

* Python
* Flask
* MySQL
* APScheduler
* Python-Decouple
* HTML + CSS (Jinja Templates)

---

## Como executar o projeto

### 1. Clonar o repositório

```
git clone https://github.com/zxkaren/automation-registry.git

cd automation-registry
```
### 2. Criar ambiente virtual (opcional, mas recomendado)
```
python -m venv .venv
```

**Ativar - Linux/Mac:**
```
source .venv/bin/activate
```
**Ativar - Windows:**
```
.venv\Scripts\activate
```

### 3. Instalar dependências
```
pip install -r requirements.txt
```
### 4. Criar arquivo de configuração

Copie o arquivo de exemplo:

**Linux/Mac:**
```
cp .env.example .env
```
**Windows:**
```
copy .env.example .env
```
### 5. Configurar o banco de dados

Crie o banco no MySQL:

```
CREATE DATABASE automation_registry;
```
Execute o script de estrutura:

```
USE automation_registry;
SOURCE database/schema.sql;
```
(Opcional) Inserir dados de exemplo:
```
SOURCE database/sample_data.sql;
```

### 6. Executar a aplicação
```
python main.py
```

A aplicação estará disponível em:
```
http://127.0.0.1:5000
```
Estrutura de Dados

**O sistema utiliza duas tabelas principais:**

projects

**Armazena o identificador do projeto:**

- id
- project_uuid
- created_at
- project_versions

**Armazena o histórico completo das versões:**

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
- Scheduler

O projeto utiliza APScheduler para execução de rotinas programadas.
```
Configuração via .env:
```

- Dia da semana
- Horário de execução
- Timezone
- Segurança
- O arquivo .env não é versionado
- Utilize o .env.example como base de configuração
- Nunca exponha credenciais reais em repositórios públicos

---

## Evoluções futuras
- Autenticação de usuários
- API REST
- Dockerização do projeto
- Deploy em nuvem
- Dashboard analítico (Power BI / API)
- Camada de autorização por perfil

### Autora

Desenvolvido por zxkaren