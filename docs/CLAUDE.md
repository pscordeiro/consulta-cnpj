# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Visão Geral do Projeto

Este é um sistema Python para processar planilhas Excel contendo CNPJs e buscar automaticamente dados de empresas na base da Receita Federal (PostgreSQL). O sistema é focado em simplicidade e eficiência, processando lotes de CNPJs de forma assíncrona.

## Estrutura do Projeto

```
Cnae Empresa/
├── README.md                         # Documentação para usuários
├── CLAUDE.md                         # Este arquivo
├── .env                              # Credenciais do banco (não versionar)
├── .gitignore                        # Arquivos ignorados
├── pyproject.toml                    # Dependências uv
├── dados/
│   ├── entrada/                      # Planilhas Excel para processar
│   └── exemplos/
│       └── MODELO_PLANILHA.md        # Especificação do formato
├── scripts/
│   ├── processar_cnpjs.py            # Script principal de processamento
│   └── receita_service.py            # Serviço completo (referência)
├── resultado/                        # Planilhas processadas (gerado)
└── .venv/                            # Ambiente virtual (gerado)
```

### Propósito de Cada Pasta

- **dados/entrada/**: Contém as planilhas Excel que serão processadas
- **dados/exemplos/**: Documentação e exemplos do formato esperado
- **scripts/**: Código Python executável
- **resultado/**: Saída do processamento (planilhas com dados preenchidos)

## Arquitetura do Sistema

### Script Principal: `scripts/processar_cnpjs.py`

Este é o script que deve ser executado para processar planilhas. Estrutura:

#### Classe `ReceitaServiceSimplificado`

**Responsabilidade**: Comunicação com banco da Receita Federal

**Métodos principais**:
- `_create_connection()`: Cria conexão async com PostgreSQL via asyncpg
- `_limpar_cnpj(cnpj)`: Remove formatação do CNPJ (pontos, barras, hífens)
- `_extrair_cnpj_basico(cnpj)`: Extrai os 8 primeiros dígitos (CNPJ básico)
- `_processar_cnaes_secundarios(conn, cnae_secundaria_str)`: Processa string de CNAEs secundários e retorna códigos e descrições
- `consultar_cnpj(cnpj)`: **Método público** - Retorna dict com razao_social, cnae_codigo, cnae_descricao, cnaes_secundarios_codigos, cnaes_secundarios_descricoes, status

**Query utilizada**:
```sql
SELECT
    e.cnpj_basico,
    e.razao_social,
    est.cnae_fiscal_principal,
    cnae.descricao as cnae_descricao,
    est.cnae_fiscal_secundaria
FROM empresa e
JOIN estabelecimento est ON e.cnpj_basico = est.cnpj_basico
LEFT JOIN cnae ON est.cnae_fiscal_principal = cnae.codigo
WHERE e.cnpj_basico = $1 AND est.cnpj_ordem = '0001'
LIMIT 1
```

**Processamento de CNAEs secundários**:
- CNAEs secundários são armazenados como string separada por vírgulas (ex: "3311200,3314718,3321000")
- O método `_processar_cnaes_secundarios()` faz query adicional para buscar descrições
- Retorna strings com códigos e descrições separados por ponto e vírgula ("; ")

**Importante**: Busca apenas a MATRIZ (cnpj_ordem = '0001'), não filiais

#### Função `processar_planilha(arquivo_entrada, arquivo_saida, coluna_cnpj)`

**Responsabilidade**: Orquestração do processamento

**Fluxo**:
1. Lê planilha Excel com pandas
2. Detecta coluna de CNPJ automaticamente (procura "cnpj" case-insensitive)
3. Adiciona 6 novas colunas: Razão Social, Código CNAE Principal, Descrição CNAE Principal, Códigos CNAEs Secundários, Descrições CNAEs Secundários, Status Processamento
4. Itera sobre CNPJs, consultando cada um
5. Adiciona delay a cada 10 requisições (evita sobrecarga)
6. Salva planilha processada
7. Exibe relatório com estatísticas

#### Função `main()`

**Responsabilidade**: Configuração e execução

- Cria pasta `resultado/` se não existir
- Define lista de arquivos a processar (entrada/saída)
- Chama `processar_planilha()` para cada arquivo

### Arquivo de Referência: `scripts/receita_service.py`

Este é o serviço original mais completo da Receita Federal. **NÃO é usado** pelo processador de CNPJs, mas serve como referência para:
- Integração com sistema de Person
- Consultas mais complexas (estabelecimentos, simples nacional, CNAEs secundários)
- Criação/sincronização de registros no banco da aplicação principal

## Banco de Dados da Receita Federal

### Configuração (arquivo .env)

```env
RECEITA_DB_HOST=cnpj-receita.ctuzzjzfp8so.us-east-2.rds.amazonaws.com
RECEITA_DB_PORT=5432
RECEITA_DB_NAME=receita_cnpj
RECEITA_DB_USER=postgres
RECEITA_DB_PASSWORD=VQWjf11yK8XhHhxGYztg
```

### Schema Relevante

**Tabelas utilizadas**:
- `empresa`: Dados básicos (cnpj_basico, razao_social, natureza_juridica, porte)
- `estabelecimento`: Dados de cada matriz/filial (cnpj completo 14 dígitos, endereço, CNAE)
- `cnae`: Códigos e descrições de atividades econômicas
- `municipio`: Códigos e nomes de municípios
- `motivo`: Motivos de situação cadastral

**Chaves importantes**:
- `cnpj_basico`: Primeiros 8 dígitos do CNPJ (identifica empresa)
- `cnpj_ordem`: 4 dígitos de ordem (0001 = matriz, outros = filiais)
- `cnpj_dv`: 2 dígitos verificadores

**CNPJ completo** = cnpj_basico (8) + cnpj_ordem (4) + cnpj_dv (2) = 14 dígitos

## Formato de Planilhas

### Entrada (em `dados/entrada/`)

**Requisitos**:
- Arquivo Excel (.xlsx)
- Pelo menos uma coluna contendo CNPJs
- Nome da coluna deve conter "cnpj" (detectado automaticamente)

**Formatos de CNPJ aceitos**:
- 14 dígitos formatado: `01.761.981/0001-52`
- 14 dígitos limpo: `01761981000152`
- 8 dígitos (básico): `01761981`

### Saída (em `resultado/`)

A planilha de saída contém:
- **Todas as colunas originais** (preservadas)
- **6 novas colunas ao final**:
  - Razão Social
  - Código CNAE Principal
  - Descrição CNAE Principal
  - Códigos CNAEs Secundários (separados por "; ")
  - Descrições CNAEs Secundários (separadas por "; ")
  - Status Processamento (`Encontrado`, `Não Encontrado`, `CNPJ Inválido`, `Erro...`)

## Executando o Sistema

### Comando

```bash
uv run python scripts/processar_cnpjs.py
```

**Importante**: Deve ser executado da **raiz do projeto** (onde está o pyproject.toml)

### Fluxo de Execução

1. Sistema carrega variáveis do .env
2. Cria pasta `resultado/` se não existir
3. Para cada arquivo configurado:
   - Lê planilha de `dados/entrada/`
   - Detecta coluna de CNPJ
   - Processa CNPJs sequencialmente
   - Mostra progresso no terminal
   - Salva resultado em `resultado/`
   - Exibe relatório de estatísticas

### Performance

- **Velocidade**: ~100-500 CNPJs/minuto (depende de latência)
- **Delay**: 0.1s a cada 10 requisições (evita sobrecarga do banco)
- **Recomendação**: Até 5.000 CNPJs por planilha

## Padrões de Código

### Async/Await

Todo código de banco usa async/await:
```python
async def consultar_cnpj(self, cnpj: str) -> dict:
    conn = await self._create_connection()
    result = await conn.fetchrow(query, cnpj_basico)
    await conn.close()
```

### Tratamento de Erros

- Try/except em todas operações de I/O
- Prints para feedback (não usa logging framework)
- Retorna dicts com status de erro em vez de exceptions

### Encoding

- Script ajustado para Windows (CP1252)
- Mensagens sem caracteres especiais (✓ → [OK])
- Importante para compatibilidade com console Windows

## Modificando o Sistema

### Adicionar Nova Planilha para Processar

Edite `scripts/processar_cnpjs.py`, função `main()`:

```python
arquivos = [
    {
        'entrada': 'dados/entrada/nova_planilha.xlsx',
        'saida': 'resultado/nova_planilha_processado.xlsx'
    }
]
```

### Buscar Campos Adicionais da Receita

1. Modifique a query em `ReceitaServiceSimplificado.consultar_cnpj()`
2. Adicione campos ao dict retornado
3. Atualize `processar_planilha()` para criar novas colunas no DataFrame
4. Atualize `df.at[idx, 'Nova Coluna']` com os novos dados

### Alterar Delay/Performance

Em `processar_planilha()`:
```python
if (idx + 1) % 10 == 0:  # Altere o 10 para outro valor
    await asyncio.sleep(0.1)  # Altere o 0.1 para outro valor
```

## Dependências (pyproject.toml)

```toml
pandas>=2.0.0      # Manipulação de planilhas Excel
openpyxl>=3.1.0    # Engine para ler/escrever .xlsx
asyncpg>=0.29.0    # Cliente PostgreSQL assíncrono
python-dotenv>=1.0.0  # Carrega variáveis do .env
```

**Gerenciador**: uv (não usa pip/poetry/conda)

**Instalação**: `uv sync --no-install-project`

## Troubleshooting

### Script não encontra planilhas

- Verificar se está executando da raiz do projeto
- Confirmar arquivos em `dados/entrada/`
- Conferir nomes exatos (case-sensitive no Linux/Mac)

### Erro de conexão com banco

- Verificar .env com credenciais corretas
- Testar conectividade de rede
- Confirmar que asyncpg está instalado

### Coluna CNPJ não detectada

- Nome da coluna deve conter "cnpj" (case-insensitive)
- Alternativa: passar parâmetro `coluna_cnpj='NOME_EXATO'`

### CNPJs não encontrados

- Verificar se é CNPJ válido (8 ou 14 dígitos)
- Confirmar se empresa existe na base da Receita
- Lembrar que busca apenas matriz (ordem 0001)

## Integração com Sistema Principal

O arquivo `scripts/receita_service.py` mostra como integrar com um sistema maior que tem:
- Modelo de dados Person/Address/Contact
- Sincronização bidirecional com Receita
- Criação automática de registros

Para usar no processador de CNPJs, seria necessário:
1. Importar models do sistema principal
2. Adaptar `processar_planilha()` para criar/atualizar registros
3. Gerenciar transações de banco de dados

## Segurança

⚠️ **IMPORTANTE**:
- `.env` contém credenciais sensíveis
- Nunca commitar .env no git
- .gitignore já configurado para ignorar .env
- Em produção, usar variáveis de ambiente ou secrets manager

## Performance e Otimizações

### Otimizações Já Implementadas

1. **Async/await**: Não bloqueia durante I/O de rede
2. **Delay controlado**: Evita sobrecarga do banco
3. **Query otimizada**: Busca apenas campos necessários
4. **LEFT JOIN em CNAE**: Funciona mesmo se CNAE não existir

### Possíveis Melhorias

1. **Batch queries**: Buscar múltiplos CNPJs em uma query
2. **Connection pool**: Reusar conexões em vez de criar/fechar
3. **Parallel processing**: Processar múltiplas planilhas simultaneamente
4. **Caching**: Cache de resultados para CNPJs repetidos
5. **Progress bar**: Usar tqdm em vez de prints

## Convenções de Nomenclatura

- **Variáveis**: snake_case (`cnpj_basico`, `arquivo_entrada`)
- **Funções**: snake_case (`consultar_cnpj`, `processar_planilha`)
- **Classes**: PascalCase (`ReceitaServiceSimplificado`)
- **Constantes**: UPPER_SNAKE_CASE (não usado neste projeto)
- **Privado**: Prefixo _ (`_create_connection`, `_limpar_cnpj`)

## Testando Mudanças

### Teste Rápido

1. Crie planilha de teste pequena (5-10 CNPJs) em `dados/entrada/`
2. Adicione à lista de arquivos em `main()`
3. Execute: `uv run python scripts/processar_cnpjs.py`
4. Verifique resultado em `resultado/`

### Validação

- Conferir se todas colunas originais foram preservadas
- Verificar se 4 novas colunas foram adicionadas
- Confirmar que CNPJs válidos têm status "Encontrado"
- Checar se CNPJs inválidos têm status apropriado

## Estrutura do Código

O código segue uma estrutura linear e clara:

1. **Imports**: Bibliotecas no topo
2. **Classe Service**: Lógica de banco de dados
3. **Função processar_planilha**: Lógica de processamento
4. **Função main**: Orquestração
5. **if __name__ == '__main__'**: Entry point

Esta organização facilita manutenção e extensão do sistema.
