# Modelo de Planilha para Processamento de CNPJs

## Formato Aceito

O sistema aceita planilhas Excel (.xlsx) com **pelo menos uma coluna contendo CNPJs**.

## Requisitos Mínimos

### 1. Coluna de CNPJ (Obrigatória)

A planilha deve ter **pelo menos uma coluna** contendo os CNPJs a serem processados.

**Nome da coluna:**
- O sistema detecta automaticamente colunas com nomes que contenham "CNPJ" (case-insensitive)
- Exemplos de nomes aceitos:
  - `CNPJ`
  - `cnpj`
  - `CNPJ LIMPO`
  - `Número CNPJ`
  - `cnpj_empresa`

**Formato dos CNPJs aceitos:**
- **14 dígitos com formatação**: `01.761.981/0001-52`
- **14 dígitos sem formatação**: `01761981000152`
- **8 dígitos (CNPJ básico)**: `01761981`

## Exemplo de Estrutura Mínima

| CNPJ |
|------|
| 01.761.981/0001-52 |
| 09.376.370/0001-00 |
| 04219324000176 |
| 12094479 |

## Exemplo com Colunas Adicionais

Você pode ter outras colunas na planilha. Elas serão preservadas:

| CNPJ | NOME EMPRESA | Observações |
|------|--------------|-------------|
| 01.761.981/0001-52 | | Cliente VIP |
| 09.376.370/0001-00 | | Novo cliente |

## Colunas Adicionadas pelo Processamento

Após o processamento, o sistema adiciona **4 novas colunas** ao final da planilha:

| Coluna | Descrição |
|--------|-----------|
| **Razão Social** | Nome oficial da empresa conforme Receita Federal |
| **Código CNAE** | Código da atividade econômica principal (CNAE fiscal) |
| **Descrição CNAE** | Descrição completa da atividade econômica |
| **Status Processamento** | Status da busca: `Encontrado`, `Não Encontrado`, `CNPJ Inválido`, ou mensagem de erro |

## Exemplo de Planilha Processada

**ANTES:**

| CNPJ | Cliente |
|------|---------|
| 01.761.981/0001-52 | Empresa A |
| 09.376.370/0001-00 | Empresa B |

**DEPOIS:**

| CNPJ | Cliente | Razão Social | Código CNAE | Descrição CNAE | Status Processamento |
|------|---------|--------------|-------------|----------------|---------------------|
| 01.761.981/0001-52 | Empresa A | UNIMED GOIANIA COOPERATIVA DE TRABALHO MEDICO | 6550200 | Planos de saúde | Encontrado |
| 09.376.370/0001-00 | Empresa B | BANCO BRADESCO S.A. | 6422100 | Bancos múltiplos, com carteira comercial | Encontrado |

## Recomendações

### ✅ Boas Práticas

1. **Use nomes claros** para a coluna de CNPJ
2. **Remova linhas vazias** antes do processamento
3. **Verifique o formato** dos CNPJs antes de processar
4. **Não use fórmulas** na coluna de CNPJ (apenas valores)
5. **Salve uma cópia** da planilha original antes de processar

### ⚠️ Evite

1. Colunas de CNPJ sem nome ou com nomes ambíguos
2. Múltiplas colunas chamadas "CNPJ" (o sistema usará a primeira)
3. CNPJs com menos de 8 dígitos
4. Caracteres especiais além de pontos, barras e hífens
5. Planilhas muito grandes (> 10.000 linhas) sem dividir em lotes

## Limites e Performance

- **Velocidade**: ~100-500 CNPJs por minuto (depende da conexão)
- **Tamanho recomendado**: Até 5.000 CNPJs por planilha
- **Formato**: Apenas arquivos .xlsx (Excel)

## Tratamento de Erros

### CNPJs Não Encontrados

Empresas não cadastradas ou CNPJs incorretos terão:
- **Razão Social**: vazio
- **Código CNAE**: vazio
- **Descrição CNAE**: vazio
- **Status**: `Não Encontrado`

### CNPJs Inválidos

CNPJs com formato incorreto terão:
- **Status**: `CNPJ Inválido`

### Erros de Conexão

Se houver problema com o banco de dados:
- **Status**: `Erro de Conexão` ou mensagem de erro específica

## Exemplos de Planilhas

Veja os exemplos em `dados/entrada/`:
- `CNPJs modelo 1.xlsx`
- `CNPJs modelo 2.xlsx`

## Dúvidas?

Consulte o README.md principal para mais informações sobre como usar o sistema.
