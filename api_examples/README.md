# API Examples

Esta pasta contém exemplos de payloads JSON para testar manualmente a API REST do Automation Registry.

Os arquivos desta pasta não fazem parte da execução principal da aplicação. Eles existem apenas para facilitar testes com `curl`, Postman, Insomnia ou outras ferramentas de consumo de API.

## Arquivos disponíveis

### `create_project_payload.json`

Payload de exemplo para criar um novo projeto usando:

```http
POST /api/v1/projects
```

### `update_project_payload.json`

Payload de exemplo para atualizar parcialmente um projeto usando:
```
PATCH /api/v1/projects/<project_id>
```
### `delete_project_payload.json`
Payload de exemplo para inativar logicamente um projeto usando:
````
DELETE /api/v1/projects/<project_id>
````

---

### Observação de Autenticação
Os exemplos não incluem o `API_TOKEN`.
Para consumir endpoints protegidos, envie o token no header:
````
Authorization: Bearer seu_token_aqui
````
Em ambiente local, o token deve estar configurado no arquivo .env.

## Observação sobre UTF-8
Os arquivos JSON devem ser mantidos em UTF-8 para preservar corretamente caracteres acentuados, como:
````
Automação
Operações
Jurídico
````
No VS Code, confirme o encoding no canto inferior direito da tela.
