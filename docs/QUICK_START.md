# Guia Rápido - CNPJ Receita Federal API

## 🚀 Start em 3 Minutos

### 1. Instalar Dependências (apenas primeira vez)

**Backend:**
```bash
# Windows PowerShell
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# Instalar pacotes Python
uv sync --no-install-project
```

**Frontend:**
```bash
cd frontend
npm install
```

### 2. Configurar .env

Certifique-se de que o arquivo `.env` na raiz existe e contém:
```env
RECEITA_DB_HOST=cnpj-receita.ctuzzjzfp8so.us-east-2.rds.amazonaws.com
RECEITA_DB_PORT=5432
RECEITA_DB_NAME=receita_cnpj
RECEITA_DB_USER=postgres
RECEITA_DB_PASSWORD=VQWjf11yK8XhHhxGYztg
```

### 3. Executar

**Terminal 1 - Backend:**
```bash
cd backend
uv run python run.py
```
✅ API rodando em http://localhost:8000

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```
✅ Frontend rodando em http://localhost:3000

### 4. Usar!

1. Abra http://localhost:3000
2. Digite alguns CNPJs ou faça upload de planilha
3. Selecione os campos desejados
4. Clique em "Consultar CNPJs"
5. Veja os resultados!

---

## 📖 Exemplo de Uso

### Consulta Simples (API)

```bash
curl -X POST http://localhost:8000/api/cnpj/query \
  -H "Content-Type: application/json" \
  -d '{
    "cnpj": "01.761.981/0001-52",
    "fields": ["razao_social", "uf"]
  }'
```

### Consulta Batch (API)

```bash
curl -X POST http://localhost:8000/api/cnpj/query-batch \
  -H "Content-Type: application/json" \
  -d '{
    "cnpjs": ["01761981000152", "09376370000100"],
    "fields": ["razao_social", "cnae_fiscal_principal"],
    "method": "batch"
  }'
```

---

## 🎯 Próximos Passos

- Leia o [README_API.md](README_API.md) completo
- Explore a documentação interativa em http://localhost:8000/docs
- Teste diferentes combinações de campos
- Compare performance batch vs individual

---

## ❓ Problemas Comuns

**Backend não inicia:**
- Verifique se o `.env` está configurado
- Teste conexão: `uv run python -c "import asyncpg"`

**Frontend não conecta:**
- Verifique se backend está rodando
- Acesse http://localhost:8000/health

**Erro no npm:**
- Delete `node_modules` e `package-lock.json`
- Execute `npm install` novamente

---

**Pronto! Agora você tem um sistema completo de consulta de CNPJs rodando localmente.**
