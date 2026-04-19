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
* Geração automática de relatórios semanais em Excel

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
├── jobs/               # Agendamentos (APScheduler)
├── services/           # Regras de negócio e manipulação de dados
├── utils/              # Cálculos e funções auxiliares
├── templates/          # Interface (HTML + Jinja)
├── static/             # Arquivos estáticos (imagens, etc)
├── data/               # Base de dados e relatórios (gerado localmente)
│
├── main.py             # Aplicação principal (Flask)
├── .env                # Variáveis de ambiente (não versionado)
├── .env.example        # Exemplo de configuração
├── requirements.txt    # Dependências
└── README.md
```

---

## Tecnologias utilizadas

* Python
* Flask
* APScheduler
* Pandas (relatórios)
* Python-Decouple
* HTML + CSS (Jinja Templates)

---

## Como executar o projeto

### 1. Clonar o repositório

```bash
git clone https://github.com/zxkaren/automation-registry.git
cd automation-registry
```

---

### 2. Criar ambiente virtual (opcional, mas recomendado)

```bash
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
.venv\Scripts\activate     # Windows
```

---

### 3. Instalar dependências

```bash
pip install -r requirements.txt
```

---

### 4. Criar arquivo de configuração

Copie o arquivo de exemplo:

```bash
cp .env.example .env
```

No Windows:

```bash
copy .env.example .env
```

---

### 5. Criar pasta de dados

**Importante**

O projeto depende da pasta `data/` para funcionar corretamente.

Crie manualmente:

```bash
mkdir data
mkdir data/reports
```

Essa pasta será utilizada para:

* armazenar o histórico (`projects_history.csv`)
* salvar os relatórios gerados automaticamente

---

### 6. Executar a aplicação

```bash
python main.py
```

A aplicação estará disponível em:

```
http://127.0.0.1:5000
```

---

## Relatórios

O sistema gera relatórios automaticamente com base na configuração definida no `.env`:

* Frequência semanal
* Horário configurável
* Saída em Excel
* Armazenamento na pasta `data/reports`

Uma informação legal é que podemos utilizar o Power Automate para enviar esses relatórios por e-mail semanalmente.

---

## Segurança

* O arquivo `.env` não é versionado
* Utilize o `.env.example` como base de configuração
* Nunca exponha credenciais reais em repositórios públicos

---

## Evoluções futuras

* Autenticação de usuários
* API REST
* Persistência em banco de dados (MySQL/PostgreSQL)
* Deploy em nuvem
* Dashboard com gráficos

---

## Autora

Desenvolvido por **zxkaren**
