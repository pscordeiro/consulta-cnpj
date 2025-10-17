# Guia de Configuracao Inicial

Este guia vai ajuda-lo a configurar o projeto **Consulta CNPJ** pela primeira vez.

## Pre-requisitos

Antes de comecar, certifique-se de ter instalado:

- **Python 3.11+** ([Download](https://www.python.org/downloads/))
- **Node.js 18+** ([Download](https://nodejs.org/))
- **Git** ([Download](https://git-scm.com/))
- **Docker** (opcional, mas recomendado) ([Download](https://www.docker.com/))
- **uv** - Gerenciador de pacotes Python ([Instalacao](https://github.com/astral-sh/uv))

## Instalacao Rapida

### Opcao 1: Docker (Recomendado)

```bash
# 1. Clone o repositorio
git clone https://github.com/seu-usuario/consulta-cnpj.git
cd consulta-cnpj

# 2. Configure as variaveis de ambiente
cp .env.example .env
# Edite .env com suas credenciais do banco

# 3. Inicie os servicos
docker-compose up -d

# 4. Acesse
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Opcao 2: Instalacao Local

```bash
# 1. Clone o repositorio
git clone https://github.com/seu-usuario/consulta-cnpj.git
cd consulta-cnpj

# 2. Configure ambiente
make setup

# 3. Configure .env
cp .env.example .env
# Edite .env com suas credenciais

# 4. Inicie os servicos
make dev
# Ou manualmente:
# Terminal 1: uv run python backend/run.py
# Terminal 2: cd frontend && npm run dev
```

## Configuracao Detalhada

### 1. Instalar uv (Gerenciador Python)

```bash
# Linux/macOS
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# Ou via pip
pip install uv
```

### 2. Configurar Backend

```bash
# Instalar dependencias
uv sync --no-install-project

# Verificar instalacao
uv run python --version
uv run python -c "import fastapi; print('FastAPI OK')"

# Testar conexao com banco (opcional)
make db-test-connection
```

### 3. Configurar Frontend

```bash
cd frontend

# Instalar dependencias
npm install

# Verificar instalacao
npm run type-check
npm run lint

# Build de teste
npm run build

cd ..
```

### 4. Configurar Variaveis de Ambiente

Edite o arquivo `.env` com suas credenciais:

```env
# Database Receita Federal
RECEITA_DB_HOST=seu-host-aqui
RECEITA_DB_PORT=5432
RECEITA_DB_NAME=receita_cnpj
RECEITA_DB_USER=seu_usuario
RECEITA_DB_PASSWORD=sua_senha

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
API_RELOAD=true
API_DEBUG=false

# CORS
CORS_ORIGINS=http://localhost:3000

# Upload
MAX_UPLOAD_SIZE=10485760
```

**IMPORTANTE:** Nunca commite o arquivo `.env` no git!

### 5. Configurar Git Hooks (Opcional, mas recomendado)

```bash
# Instalar pre-commit
pip install pre-commit

# Instalar hooks
pre-commit install

# Testar (opcional)
pre-commit run --all-files
```

## Testando a Instalacao

### Testar Backend

```bash
# Iniciar servidor
uv run python backend/run.py

# Em outro terminal, testar health check
curl http://localhost:8000/api/health

# Testar consulta (ajuste o CNPJ)
curl -X POST http://localhost:8000/api/cnpj/query \
  -H "Content-Type: application/json" \
  -d '{"cnpj":"01761981000152","fields":["razao_social"]}'
```

### Testar Frontend

```bash
cd frontend
npm run dev

# Abra o navegador em http://localhost:3000
```

### Testar Docker

```bash
# Build
docker-compose build

# Start
docker-compose up -d

# Logs
docker-compose logs -f

# Status
docker-compose ps

# Stop
docker-compose down
```

## Comandos Uteis (Makefile)

O projeto inclui um Makefile com comandos uteis:

```bash
# Ver todos os comandos
make help

# Setup completo
make setup

# Desenvolvimento
make dev                # Inicia backend + frontend
make dev-backend        # Apenas backend
make dev-frontend       # Apenas frontend

# Docker
make docker-up          # Inicia servicos
make docker-down        # Para servicos
make docker-logs        # Ver logs

# Testes
make test               # Todos os testes
make test-backend       # Testes backend
make test-frontend      # Testes frontend

# Qualidade de codigo
make lint               # Linter
make format             # Formatar codigo
make check              # Linter + format + testes

# Limpeza
make clean              # Limpar build artifacts
make clean-all          # Limpeza profunda
```

## Estrutura de Pastas

```
consulta-cnpj/
├── backend/              # API FastAPI
│   ├── app/
│   │   ├── api/         # Endpoints
│   │   ├── core/        # Config e database
│   │   ├── models/      # Schemas Pydantic
│   │   └── services/    # Logica de negocio
│   ├── Dockerfile
│   └── run.py
├── frontend/            # Interface Nuxt 3
│   ├── pages/          # Paginas
│   ├── components/     # Componentes Vue
│   ├── composables/    # Composables
│   ├── Dockerfile
│   └── package.json
├── scripts/            # Scripts batch
│   └── processar_cnpjs.py
├── dados/              # Dados entrada/saida
│   ├── entrada/       # Excel para processar
│   └── exemplos/      # Modelos
├── resultado/          # Excel processados
├── docs/              # Documentacao
├── .github/           # CI/CD
│   └── workflows/
├── docker-compose.yml
├── Makefile
├── pyproject.toml
├── .env.example
└── README.md
```

## Troubleshooting

### Erro: Porta ja em uso

```bash
# Backend (porta 8000)
# Linux/Mac
lsof -ti:8000 | xargs kill -9

# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Frontend (porta 3000)
# Similar ao acima, troque 8000 por 3000
```

### Erro: Conexao com banco

1. Verifique credenciais no `.env`
2. Teste conectividade de rede ao banco
3. Verifique se o banco permite conexoes externas
4. Confira IP/host e porta

```bash
# Testar manualmente
psql "postgresql://USER:PASSWORD@HOST:PORT/DATABASE"
```

### Erro: Dependencias nao encontradas

```bash
# Backend
rm -rf .venv
uv sync --no-install-project

# Frontend
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### Erro: Docker build falha

```bash
# Limpar cache do Docker
docker system prune -a

# Rebuild sem cache
docker-compose build --no-cache
```

## Proximos Passos

Apos a instalacao:

1. Leia a [Documentacao da API](docs/README_API.md)
2. Veja o [Guia de Inicio Rapido](docs/QUICK_START.md)
3. Explore a [API interativa](http://localhost:8000/docs)
4. Leia o [Guia de Contribuicao](CONTRIBUTING.md)

## Suporte

- Documentacao: [docs/](docs/)
- Issues: [GitHub Issues](https://github.com/seu-usuario/consulta-cnpj/issues)
- Discussoes: [GitHub Discussions](https://github.com/seu-usuario/consulta-cnpj/discussions)

---

Bem-vindo ao **Consulta CNPJ**!
