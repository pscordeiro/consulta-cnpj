# Guia de Contribuicao

Obrigado por considerar contribuir com o **Consulta CNPJ**! Este guia vai ajuda-lo a comecar.

## Codigo de Conduta

Este projeto adota um Codigo de Conduta. Ao participar, voce concorda em seguir seus termos. Por favor, reporte comportamentos inaceitaveis para [seu-email@example.com].

## Como Posso Contribuir?

### Reportando Bugs

Antes de criar um bug report, verifique se o problema ja nao foi reportado. Se encontrar um issue existente, adicione um comentario em vez de criar um novo.

**Como Reportar um Bug:**

1. **Use um titulo claro e descritivo**
2. **Descreva os passos exatos para reproduzir o problema**
3. **Forneça exemplos especificos**
4. **Descreva o comportamento observado e o esperado**
5. **Inclua screenshots se possivel**
6. **Informe seu ambiente (SO, versoes Python/Node)**

**Template de Bug Report:**

```markdown
## Descricao
[Descricao clara do bug]

## Passos para Reproduzir
1. Va para '...'
2. Clique em '...'
3. Role ate '...'
4. Veja o erro

## Comportamento Esperado
[O que deveria acontecer]

## Comportamento Atual
[O que acontece atualmente]

## Screenshots
[Se aplicavel]

## Ambiente
- OS: [ex: Windows 11, Ubuntu 22.04]
- Python: [ex: 3.11.5]
- Node: [ex: 18.17.0]
- Browser: [ex: Chrome 120]
```

### Sugerindo Melhorias

**Como Sugerir uma Melhoria:**

1. **Use um titulo claro e descritivo**
2. **Forneça uma descricao detalhada da melhoria**
3. **Explique por que essa melhoria seria util**
4. **Liste exemplos de como funcionaria**

### Pull Requests

**Processo:**

1. Fork o repositorio
2. Crie uma branch para sua feature (`git checkout -b feature/MinhaFeature`)
3. Faca suas mudancas
4. Commit com mensagens claras (`git commit -m 'Adiciona MinhaFeature'`)
5. Push para sua branch (`git push origin feature/MinhaFeature`)
6. Abra um Pull Request

**Diretrizes para PRs:**

- Siga os padroes de codigo do projeto
- Atualize a documentacao se necessario
- Adicione testes para novas funcionalidades
- Certifique-se de que todos os testes passam
- Mantenha commits atomicos e bem descritos
- Referencie issues relacionados

## Configuracao do Ambiente de Desenvolvimento

### Backend (Python)

```bash
# Clone o repositorio
git clone https://github.com/seu-usuario/consulta-cnpj.git
cd consulta-cnpj

# Instale o uv (se ainda nao tiver)
pip install uv

# Instale as dependencias
uv sync --no-install-project

# Configure as variaveis de ambiente
cp .env.example .env
# Edite .env com suas credenciais

# Execute os testes
uv run pytest tests/ -v

# Execute o linter
uv run flake8 .

# Execute o formatter
uv run black .

# Execute o type checker
uv run mypy .

# Inicie o servidor de desenvolvimento
uv run python backend/run.py
```

### Frontend (Node.js)

```bash
# Entre na pasta do frontend
cd frontend

# Instale as dependencias
npm install

# Execute os testes
npm run test

# Execute o linter
npm run lint

# Execute o formatter
npm run format

# Inicie o servidor de desenvolvimento
npm run dev
```

### Docker

```bash
# Build das imagens
docker-compose build

# Inicie os servicos
docker-compose up -d

# Veja os logs
docker-compose logs -f

# Pare os servicos
docker-compose down
```

## Padroes de Codigo

### Python

- **Formatter:** Black (linha de 88 caracteres)
- **Linter:** Flake8 ou Ruff
- **Type hints:** Obrigatorios para funcoes publicas
- **Docstrings:** Google style
- **Imports:** Organizados por isort
- **Nomenclatura:**
  - Classes: `PascalCase`
  - Funcoes/variaveis: `snake_case`
  - Constantes: `UPPER_SNAKE_CASE`
  - Privado: prefixo `_`

**Exemplo:**

```python
from typing import Optional

def consultar_cnpj(cnpj: str, fields: Optional[list[str]] = None) -> dict:
    """
    Consulta dados de um CNPJ na Receita Federal.

    Args:
        cnpj: CNPJ a ser consultado (com ou sem formatacao)
        fields: Lista de campos a retornar (opcional)

    Returns:
        Dict com os dados do CNPJ

    Raises:
        ValueError: Se o CNPJ for invalido
    """
    # Implementacao...
    pass
```

### TypeScript/JavaScript

- **Formatter:** Prettier
- **Linter:** ESLint
- **Style guide:** Airbnb ou Standard
- **Nomenclatura:**
  - Classes/Componentes: `PascalCase`
  - Funcoes/variaveis: `camelCase`
  - Constantes: `UPPER_SNAKE_CASE`
  - Arquivos componentes: `PascalCase.vue`
  - Arquivos utils: `kebab-case.ts`

**Exemplo:**

```typescript
interface CNPJQueryParams {
  cnpj: string;
  fields?: string[];
}

export const useReceitaApi = () => {
  const query = async (params: CNPJQueryParams): Promise<CNPJData> => {
    // Implementacao...
  };

  return { query };
};
```

### Mensagens de Commit

Siga o padrao [Conventional Commits](https://www.conventionalcommits.org/):

```
<tipo>(<escopo>): <descricao>

[corpo opcional]

[rodape opcional]
```

**Tipos:**

- `feat`: Nova feature
- `fix`: Correcao de bug
- `docs`: Mudancas na documentacao
- `style`: Formatacao (nao afeta logica)
- `refactor`: Refatoracao (nao adiciona feature nem corrige bug)
- `perf`: Melhoria de performance
- `test`: Adiciona ou corrige testes
- `chore`: Tarefas de build, CI, etc

**Exemplos:**

```
feat(api): adiciona endpoint de consulta em batch

fix(frontend): corrige paginacao na tabela de resultados

docs(readme): atualiza instrucoes de instalacao

refactor(backend): simplifica logica de conexao com banco

test(api): adiciona testes para endpoint de upload
```

## Estrutura de Testes

### Backend (pytest)

```python
# tests/test_receita_service.py
import pytest
from app.services.receita_service import ReceitaService

@pytest.fixture
async def receita_service():
    service = ReceitaService()
    yield service
    await service.close()

@pytest.mark.asyncio
async def test_consultar_cnpj_valido(receita_service):
    """Testa consulta de CNPJ valido"""
    result = await receita_service.consultar_cnpj("01761981000152")
    assert result["status"] == "Encontrado"
    assert "razao_social" in result

@pytest.mark.asyncio
async def test_consultar_cnpj_invalido(receita_service):
    """Testa consulta de CNPJ invalido"""
    result = await receita_service.consultar_cnpj("00000000000000")
    assert result["status"] == "Nao Encontrado"
```

### Frontend (Vitest)

```typescript
// components/__tests__/ResultsTable.spec.ts
import { describe, it, expect } from 'vitest';
import { mount } from '@vue/test-utils';
import ResultsTable from '../ResultsTable.vue';

describe('ResultsTable', () => {
  it('renderiza a tabela com dados', () => {
    const wrapper = mount(ResultsTable, {
      props: {
        data: [
          { cnpj: '01.761.981/0001-52', razao_social: 'EMPRESA TESTE' }
        ]
      }
    });
    expect(wrapper.text()).toContain('EMPRESA TESTE');
  });
});
```

## Documentacao

- Atualize o README.md se adicionar novas features
- Documente endpoints da API no OpenAPI/Swagger
- Adicione comentarios em codigo complexo
- Mantenha o CHANGELOG.md atualizado

## Revisao de Codigo

Todos os PRs serao revisados antes do merge. A revisao verifica:

- Codigo segue os padroes do projeto
- Testes passam e coverage nao diminui
- Documentacao esta atualizada
- Sem conflitos com a branch principal
- Mensagens de commit sao claras

## Versoes e Releases

- Usamos [Semantic Versioning](https://semver.org/)
- Formato: `MAJOR.MINOR.PATCH`
- Mudancas breaking: incrementa MAJOR
- Novas features: incrementa MINOR
- Bug fixes: incrementa PATCH

## Comunidade

- GitHub Issues: Para bugs e feature requests
- GitHub Discussions: Para perguntas e discussoes gerais
- Email: [seu-email@example.com]

## Reconhecimento

Todos os contribuidores serao listados no README.md e no CONTRIBUTORS.md.

---

Obrigado por contribuir com o **Consulta CNPJ**! Suas contribuicoes tornam este projeto melhor para todos.
