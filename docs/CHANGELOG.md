# Changelog

Todas as mudancas notaveis neste projeto serao documentadas neste arquivo.

O formato e baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.0.0/),
e este projeto adere ao [Versionamento Semantico](https://semver.org/lang/pt-BR/).

## [Unreleased]

### A Fazer
- Implementar autenticacao JWT
- Adicionar cache com Redis
- Criar sistema de webhooks
- Aumentar cobertura de testes para >80%
- Adicionar monitoramento com Sentry/Prometheus
- Implementar rate limiting avancado

## [1.0.0] - 2025-01-XX

### Adicionado
- Interface web moderna com Nuxt 3 e Tailwind CSS
- API REST completa com FastAPI
- Processamento batch de planilhas Excel
- Consulta individual e em lote de CNPJs
- Seletor dinamico de campos para retorno
- Dark mode no frontend
- Documentacao OpenAPI/Swagger
- Docker e docker-compose para deploy
- CI/CD com GitHub Actions
- Documentacao completa (README, CONTRIBUTING, SECURITY)
- Testes automatizados (backend e frontend)
- Linting e formatacao de codigo
- Health checks para servicos

### Seguranca
- Validacao de inputs com Pydantic
- CORS configuravel
- Rate limiting basico
- Arquivos .env para secrets
- Containers Docker rodando como non-root

---

## Como Atualizar este Changelog

### Tipos de Mudancas

- **Adicionado** para novas funcionalidades
- **Modificado** para mudancas em funcionalidades existentes
- **Descontinuado** para funcionalidades que serao removidas
- **Removido** para funcionalidades removidas
- **Corrigido** para correcoes de bugs
- **Seguranca** para vulnerabilidades corrigidas

### Exemplo de Entrada

```markdown
## [1.1.0] - 2025-02-15

### Adicionado
- Sistema de cache com Redis para melhor performance
- Autenticacao JWT para endpoints protegidos
- Webhooks para notificacoes de processamento

### Modificado
- Melhorado algoritmo de busca para 2x mais rapido
- Interface do usuario redesenhada

### Corrigido
- Bug na paginacao da tabela de resultados
- Erro ao fazer upload de arquivos grandes
```

---

[Unreleased]: https://github.com/seu-usuario/consulta-cnpj/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/seu-usuario/consulta-cnpj/releases/tag/v1.0.0
