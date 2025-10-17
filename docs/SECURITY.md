# Politica de Seguranca

## Versoes Suportadas

Atualmente, estamos fornecendo atualizacoes de seguranca para as seguintes versoes:

| Versao | Suportada          |
| ------ | ------------------ |
| 1.x    | :white_check_mark: |
| < 1.0  | :x:                |

## Reportando uma Vulnerabilidade

A seguranca do **Consulta CNPJ** e levada muito a serio. Agradecemos a comunidade por nos ajudar a manter o projeto seguro.

### Como Reportar

**IMPORTANTE:** **NAO** crie issues publicas no GitHub para vulnerabilidades de seguranca.

Se voce descobriu uma vulnerabilidade de seguranca, por favor reporte de forma responsavel:

1. **Email:** Envie um email para [seu-email@example.com] com:
   - Descricao detalhada da vulnerabilidade
   - Passos para reproduzir
   - Impacto potencial
   - Sugestoes de correcao (se tiver)

2. **Resposta:** Voce recebera uma confirmacao em ate 48 horas

3. **Atualizacoes:** Manteremos voce informado sobre o progresso da correcao

4. **Divulgacao:** Apos a correcao, publicaremos um security advisory

### O que Esperar

- **Confirmacao:** Resposta inicial em 48 horas
- **Atualizacoes:** Status report a cada 7 dias
- **Timeline:** Correcao em ate 90 dias (dependendo da complexidade)
- **Credito:** Reconhecimento publico (se desejar)

## Boas Praticas de Seguranca

### Para Usuarios

#### Variaveis de Ambiente

- **NUNCA** commite arquivos `.env` com credenciais reais
- Use `.env.example` como template
- Mantenha credenciais do banco seguras
- Rotacione senhas periodicamente

#### Banco de Dados

- Use conexoes SSL/TLS quando possivel
- Limite acesso ao banco apenas aos IPs necessarios
- Monitore logs de acesso
- Configure backups automaticos

#### API

- Use HTTPS em producao
- Configure CORS adequadamente
- Implemente rate limiting
- Monitore requisicoes suspeitas

### Para Desenvolvedores

#### Dependencias

- Mantenha dependencias atualizadas
- Use `npm audit` e `pip-audit` regularmente
- Revise dependencias antes de adicionar
- Use versoes especificas no `package.json` e `pyproject.toml`

#### Codigo

- Valide todas as entradas de usuario
- Sanitize dados antes de usar em queries
- Use prepared statements / parametrized queries
- Nunca exponha stack traces em producao
- Implemente logging adequado

#### Secrets

- Use variaveis de ambiente para secrets
- Considere usar secret managers (AWS Secrets Manager, Azure Key Vault)
- Nunca hardcode credenciais
- Adicione secrets aos arquivos `.gitignore`

#### Docker

- Use imagens oficiais e verificadas
- Mantenha imagens atualizadas
- Execute containers como non-root user
- Escaneie imagens com `trivy` ou similar

## Vulnerabilidades Conhecidas

### Historico

Nenhuma vulnerabilidade foi reportada ate o momento.

Atualizacoes serao listadas aqui conforme necessario.

## Configuracoes de Seguranca Recomendadas

### Backend (FastAPI)

```python
# Configuracoes de seguranca recomendadas

# CORS
CORS_ORIGINS = ["https://seu-dominio.com"]  # Nunca use "*" em producao
CORS_ALLOW_CREDENTIALS = True

# Rate Limiting
RATE_LIMIT_PER_MINUTE = 60

# Session
SESSION_COOKIE_SECURE = True  # Apenas HTTPS
SESSION_COOKIE_HTTPONLY = True  # Previne XSS
SESSION_COOKIE_SAMESITE = "lax"  # Previne CSRF

# Headers de seguranca
SECURE_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "X-XSS-Protection": "1; mode=block",
    "Strict-Transport-Security": "max-age=31536000; includeSubDomains"
}
```

### Frontend (Nuxt)

```typescript
// nuxt.config.ts
export default defineNuxtConfig({
  // Security headers
  routeRules: {
    '/**': {
      headers: {
        'X-Frame-Options': 'DENY',
        'X-Content-Type-Options': 'nosniff',
        'X-XSS-Protection': '1; mode=block',
        'Referrer-Policy': 'strict-origin-when-cross-origin'
      }
    }
  },

  // Sanitize user inputs
  // Use DOMPurify para sanitizacao
})
```

### Nginx (Producao)

```nginx
# Adicione headers de seguranca
add_header X-Frame-Options "DENY" always;
add_header X-Content-Type-Options "nosniff" always;
add_header X-XSS-Protection "1; mode=block" always;
add_header Referrer-Policy "strict-origin-when-cross-origin" always;
add_header Content-Security-Policy "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline';" always;

# SSL/TLS
ssl_protocols TLSv1.2 TLSv1.3;
ssl_ciphers HIGH:!aNULL:!MD5;
ssl_prefer_server_ciphers on;

# Rate limiting
limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;
limit_req zone=api burst=20 nodelay;
```

## Checklist de Seguranca

Antes de fazer deploy em producao:

### Infraestrutura
- [ ] HTTPS configurado com certificado valido
- [ ] Firewall configurado (apenas portas necessarias)
- [ ] SSH com autenticacao por chave (nao senha)
- [ ] Backups automaticos configurados
- [ ] Monitoramento e alertas ativos

### Aplicacao
- [ ] Variaveis de ambiente configuradas
- [ ] Debug mode desativado
- [ ] Logs configurados (sem expor dados sensiveis)
- [ ] Rate limiting implementado
- [ ] CORS configurado corretamente
- [ ] Validacao de entrada em todos endpoints
- [ ] Error handling sem expor stack traces

### Banco de Dados
- [ ] Acesso restrito por IP/VPC
- [ ] SSL/TLS habilitado
- [ ] Usuario com permissoes minimas
- [ ] Backups automaticos
- [ ] Auditoria de acesso habilitada

### Docker
- [ ] Imagens escaneadas (sem vulnerabilidades criticas)
- [ ] Containers rodando como non-root
- [ ] Secrets via Docker secrets ou variaveis de ambiente
- [ ] Rede isolada

## Recursos Adicionais

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [FastAPI Security](https://fastapi.tiangolo.com/tutorial/security/)
- [Vue.js Security](https://vuejs.org/guide/best-practices/security.html)
- [Docker Security Best Practices](https://docs.docker.com/develop/security-best-practices/)

## Contato

Para questoes de seguranca:
- Email: [seu-email@example.com]
- PGP Key: [fingerprint] (se aplicavel)

Para outras questoes:
- GitHub Issues: https://github.com/seu-usuario/consulta-cnpj/issues
- GitHub Discussions: https://github.com/seu-usuario/consulta-cnpj/discussions

---

Agradecemos por ajudar a manter o **Consulta CNPJ** seguro!
