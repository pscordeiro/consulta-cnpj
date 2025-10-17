# Consulta CNPJ

<div align="center">

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.11+-blue.svg)
![Node](https://img.shields.io/badge/node-18+-green.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-009688.svg)
![Nuxt](https://img.shields.io/badge/Nuxt-3.x-00DC82.svg)

**Sistema completo para consulta de dados de CNPJs direto da base da Receita Federal**

[Features](#-features) •
[Quick Start](#-quick-start) •
[Documentação](#-documentacao) •
[API](#-api) •
[Contribuir](#-contribuindo)

</div>

---

## Sobre o Projeto

O **Consulta CNPJ** é uma solução completa e moderna para consultar informações de empresas brasileiras diretamente na base de dados da Receita Federal. O sistema oferece três formas de uso:

- **Interface Web** moderna e intuitiva (Nuxt 3 + Tailwind)
- **API REST** completa com documentação OpenAPI
- **Processamento em Batch** para grandes volumes de CNPJs via Excel

### Principais Diferenciais

- Dados diretos da Receita Federal (PostgreSQL oficial)
- Processamento assíncrono de alta performance
- Suporte a consultas individuais e em lote
- Interface responsiva com dark mode
- Seleção dinâmica de campos para retorno
- Export de resultados para Excel

---

## Features

### Interface Web

- Consulta individual de CNPJs com autocomplete
- Busca em lote via upload de planilhas Excel
- Seletor dinâmico de campos de retorno
- Tabela de resultados com paginação e ordenação
- Dark mode persistente
- Design responsivo (mobile-first)
- Loading states e error handling

### API REST

- Endpoint de consulta individual
- Endpoint de consulta em batch
- Listagem de campos disponíveis
- Upload e processamento de arquivos Excel
- Health check
- Documentação OpenAPI/Swagger
- CORS configurado
- Rate limiting

### Processamento Batch

- Script standalone para processamento offline
- Suporte a arquivos Excel (.xlsx)
- Detecção automática de coluna CNPJ
- Preenchimento automático de dados
- Relatório de estatísticas
- Controle de performance

### Dados Disponíveis

- Razão Social
- CNAE Principal (código e descrição)
- CNAEs Secundários (códigos e descrições)
- Endereço completo
- Situação cadastral
- Porte da empresa
- Natureza jurídica
- Capital social
- E muito mais...

---

## Quick Start

### Pré-requisitos

- Python 3.11+
- Node.js 18+
- [uv](https://github.com/astral-sh/uv) (gerenciador de pacotes Python)
- Git

### Instalação Rápida

```bash
# Clone o repositório
git clone https://github.com/seu-usuario/consulta-cnpj.git
cd consulta-cnpj

# Configure as variáveis de ambiente
cp .env.example .env
# Edite .env com suas credenciais do banco Receita Federal

# Instale as dependências
uv sync --no-install-project
cd frontend && npm install

# Execute o backend
cd ..
uv run python backend/run.py

# Em outro terminal, execute o frontend
cd frontend
npm run dev
```

Acesse: http://localhost:3000

### Docker (Recomendado)

```bash
# Clone e configure
git clone https://github.com/seu-usuario/consulta-cnpj.git
cd consulta-cnpj
cp .env.example .env

# Inicie todos os serviços
docker-compose up -d

# Acesse
# Frontend: http://localhost:3000
# Backend: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

---

## Arquitetura

```
┌─────────────────────────────────────────────────────────┐
│                     CONSULTA CNPJ                        │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  ┌──────────────┐      ┌──────────────┐      ┌────────┐│
│  │   Frontend   │─────▶│   Backend    │─────▶│ Receita││
│  │   Nuxt 3     │◀─────│   FastAPI    │◀─────│   DB   ││
│  │   Tailwind   │      │   AsyncPG    │      │  PG 14 ││
│  └──────────────┘      └──────────────┘      └────────┘│
│                                                          │
│  ┌──────────────┐                                       │
│  │    Scripts   │──────────────────────────────────────▶│
│  │    Batch     │           Direct Connection           │
│  │   Pandas     │                                       │
│  └──────────────┘                                       │
└─────────────────────────────────────────────────────────┘
```

### Stack Tecnológica

**Backend:**
- FastAPI (framework web assíncrono)
- AsyncPG (cliente PostgreSQL async)
- Pydantic (validação de dados)
- Python-dotenv (variáveis de ambiente)
- Pandas & OpenPyXL (processamento Excel)

**Frontend:**
- Nuxt 3 (framework Vue.js)
- Tailwind CSS (styling)
- Radix Vue (componentes UI)
- VueUse (composables)
- TypeScript (type safety)

**Infraestrutura:**
- PostgreSQL 14 (Receita Federal)
- Docker & Docker Compose
- GitHub Actions (CI/CD)

---

## Estrutura do Projeto

```
consulta-cnpj/
├── backend/                 # API FastAPI
│   ├── app/
│   │   ├── api/
│   │   │   └── endpoints/  # Endpoints da API
│   │   ├── core/           # Configurações e database
│   │   ├── models/         # Schemas Pydantic
│   │   └── services/       # Lógica de negócio
│   ├── run.py              # Script de execução
│   └── uploads/            # Upload temporário
├── frontend/               # Interface Nuxt 3
│   ├── pages/             # Páginas da aplicação
│   ├── components/        # Componentes Vue
│   ├── composables/       # Composables (useReceitaApi)
│   └── assets/            # CSS e assets estáticos
├── scripts/               # Scripts batch
│   ├── processar_cnpjs.py # Processador principal
│   └── receita_service.py # Serviço Receita (referência)
├── dados/                 # Dados de entrada/saída
│   ├── entrada/          # Excel para processar
│   └── exemplos/         # Modelos e exemplos
├── resultado/            # Excel processados (output)
├── docs/                 # Documentação detalhada
│   ├── README_API.md     # Documentação API
│   └── QUICK_START.md    # Guia rápido
├── .env.example          # Template de variáveis
├── docker-compose.yml    # Orquestração Docker
└── pyproject.toml        # Dependências Python
```

---

## Documentacao

### Documentação Completa

- [Guia de Início Rápido](docs/QUICK_START.md)
- [Documentação da API](docs/README_API.md)
- [Formato de Planilhas](dados/exemplos/MODELO_PLANILHA.md)

### API Interativa

Após iniciar o backend, acesse:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Exemplos de Uso

#### Consulta Individual via API

```bash
curl -X POST "http://localhost:8000/api/cnpj/query" \
  -H "Content-Type: application/json" \
  -d '{
    "cnpj": "01.761.981/0001-52",
    "fields": ["razao_social", "cnae_principal", "situacao_cadastral"]
  }'
```

#### Consulta em Batch via API

```bash
curl -X POST "http://localhost:8000/api/cnpj/query-batch" \
  -H "Content-Type: application/json" \
  -d '{
    "cnpjs": ["01761981000152", "00000000000191"],
    "fields": ["razao_social", "cnae_principal"]
  }'
```

#### Processamento via Script

```bash
# Coloque sua planilha em dados/entrada/
uv run python scripts/processar_cnpjs.py

# Resultado será salvo em resultado/
```

---

## API

### Endpoints Principais

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| POST | `/api/cnpj/query` | Consulta CNPJ individual |
| POST | `/api/cnpj/query-batch` | Consulta múltiplos CNPJs |
| GET | `/api/cnpj/fields` | Lista campos disponíveis |
| POST | `/api/cnpj/upload` | Upload de arquivo Excel |
| GET | `/api/cnpj/process-file/{id}` | Processa arquivo enviado |
| GET | `/api/health` | Health check |

### Campos Disponíveis

```json
[
  "razao_social",
  "nome_fantasia",
  "cnae_principal_codigo",
  "cnae_principal_descricao",
  "cnaes_secundarios_codigos",
  "cnaes_secundarios_descricoes",
  "situacao_cadastral",
  "data_situacao_cadastral",
  "porte_empresa",
  "natureza_juridica",
  "capital_social",
  "logradouro",
  "numero",
  "complemento",
  "bairro",
  "municipio",
  "uf",
  "cep",
  "email",
  "telefone"
]
```

---

## Configuracao

### Variáveis de Ambiente

Crie um arquivo `.env` na raiz do projeto:

```env
# Database Receita Federal
RECEITA_DB_HOST=seu-host.rds.amazonaws.com
RECEITA_DB_PORT=5432
RECEITA_DB_NAME=receita_cnpj
RECEITA_DB_USER=seu_usuario
RECEITA_DB_PASSWORD=sua_senha

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
API_RELOAD=true

# CORS (Frontend URLs permitidas)
CORS_ORIGINS=http://localhost:3000,http://localhost:5173

# Upload
MAX_UPLOAD_SIZE=10485760  # 10 MB
```

### Frontend (.env no frontend/)

```env
NUXT_PUBLIC_API_URL=http://localhost:8000
```

---

## Desenvolvimento

### Instalação Local

```bash
# Backend
uv sync --no-install-project
uv run python backend/run.py

# Frontend
cd frontend
npm install
npm run dev

# Processar planilhas
uv run python scripts/processar_cnpjs.py
```

### Executando Testes

```bash
# Backend
uv run pytest tests/ -v --cov

# Frontend
cd frontend
npm run test
npm run test:e2e
```

### Code Quality

```bash
# Backend
uv run black .
uv run flake8 .
uv run mypy .

# Frontend
cd frontend
npm run lint
npm run format
```

---

## Contribuindo

Contribuições são muito bem-vindas! Por favor, leia nosso [Guia de Contribuição](CONTRIBUTING.md) antes de enviar PRs.

### Como Contribuir

1. Fork o projeto
2. Crie sua feature branch (`git checkout -b feature/MinhaFeature`)
3. Commit suas mudanças (`git commit -m 'Adiciona MinhaFeature'`)
4. Push para a branch (`git push origin feature/MinhaFeature`)
5. Abra um Pull Request

### Código de Conduta

Este projeto adota um [Código de Conduta](CODE_OF_CONDUCT.md). Ao participar, você concorda em seguir seus termos.

---

## Seguranca

Se você descobrir alguma vulnerabilidade de segurança, por favor veja nosso [Security Policy](SECURITY.md).

**NÃO** abra issues públicas para problemas de segurança.

---

## Roadmap

- [x] Interface web básica
- [x] API REST completa
- [x] Processamento batch
- [x] Documentação OpenAPI
- [ ] Autenticação JWT
- [ ] Cache Redis
- [ ] Webhooks
- [ ] Testes automatizados (>80% coverage)
- [ ] CI/CD completo
- [ ] Deploy AWS/GCP
- [ ] Rate limiting avançado
- [ ] Monitoramento (Sentry/Prometheus)

---

## Licenca

Este projeto está licenciado sob a licença MIT - veja o arquivo [LICENSE](LICENSE) para detalhes.

---

## Autores

- **Paulo Cordeiro** - *Desenvolvimento inicial* - [@seu-usuario](https://github.com/seu-usuario)

---

## Agradecimentos

- Receita Federal do Brasil pelos dados públicos
- Comunidade FastAPI
- Comunidade Nuxt.js
- Todos os contribuidores do projeto

---

## Suporte

- Documentação: [docs/](docs/)
- Issues: [GitHub Issues](https://github.com/seu-usuario/consulta-cnpj/issues)
- Discussões: [GitHub Discussions](https://github.com/seu-usuario/consulta-cnpj/discussions)

---

<div align="center">

**[⬆ Voltar ao topo](#consulta-cnpj)**

Feito com ❤️ por [Paulo Cordeiro](https://github.com/seu-usuario)

</div>
