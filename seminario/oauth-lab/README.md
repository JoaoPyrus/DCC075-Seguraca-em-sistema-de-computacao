# OAuth Lab — Sistema médico com Authorization Code + PKCE + RBAC

Sistema de **prontuário médico** (prontuário, consulta, receita, vacinação) cujos endpoints
são protegidos por **OpenID Connect** (Authorization Code Flow com PKCE, `state`, `nonce`)
contra um **Keycloak** local, e por **RBAC** com negação por padrão e verificação em nível de
objeto. Uma variável `VULN` liga, isoladamente, cada falha de configuração a demonstrar.

## Pré-requisitos

- Node.js 20+ (testado com 24) — usa `fetch` nativo e `--env-file`.
- Docker (para o Keycloak).

## 1. Subir o Keycloak (IdP)

```bash
docker run -d --name kc-lab -p 8080:8080 \
  -e KC_BOOTSTRAP_ADMIN_USERNAME=admin -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \
  -v "$PWD/keycloak/realm-lab.json:/opt/keycloak/data/import/realm-lab.json:ro" \
  quay.io/keycloak/keycloak:26.0 start-dev --import-realm
```

O realm `lab` é importado com um cliente confidencial `oauth-lab` (redirect URI exata
`http://localhost:3000/callback`, **PKCE S256 obrigatório**), os papéis `paciente`, `medico`,
`enfermeiro`, `recepcionista`, `admin` e um usuário por papel:

| usuário | senha | papel |
|---|---|---|
| `ana`, `bruno` | `ana123`, `bruno123` | paciente |
| `marta` | `marta123` | medico |
| `joao` | `joao123` | enfermeiro |
| `rita` | `rita123` | recepcionista |
| `carlos` | `carlos123` | admin |

Admin console: <http://localhost:8080> (admin/admin). Pronto quando
`curl -sf localhost:8080/realms/lab/.well-known/openid-configuration` responder.

## 2. Rodar o app e o "atacante"

```bash
cp .env.example .env          # ajuste KC_CLIENT_SECRET para o secret do realm
npm install
npm run sink                  # servidor do atacante na porta 4000 (outro terminal)
npm run app                   # app na porta 3000
```

Acesse <http://localhost:3000>, faça login como qualquer usuário acima.

## 3. Recursos e papéis (RBAC)

| Endpoint | paciente | medico | enfermeiro | recepcionista | admin |
|---|---|---|---|---|---|
| `GET /api/consultas` | próprias | ✓ | ✓ | ✓ | ✓ |
| `POST /api/consultas` | — | ✓ | — | ✓ | ✓ |
| `GET /api/prontuarios/:id` | só o próprio | ✓ | ✓ | — | ✓ |
| `POST /api/receitas` | — | ✓ | — | — | — |
| `GET /api/receitas/:id` | só o próprio | ✓ | — | — | ✓ |
| `POST /api/vacinacao` | — | ✓ | ✓ | — | — |
| `GET /api/vacinacao/:id` | só o próprio | ✓ | ✓ | — | ✓ |
| `GET /api/admin/usuarios` | — | — | — | — | ✓ |

Anônimo recebe **401**; papel sem permissão recebe **403**. A matriz real está em
`evidencias/rbac-matrix.txt`.

## 4. Cenários de falha (modo seguro × `VULN`)

```bash
VULN=state   npm run app      # ou redirect / leak / scope / idor
```

| `VULN=` | O que fica vulnerável | Como demonstrar | Correção (modo seguro) |
|---|---|---|---|
| `state` | sem `state`/`nonce` | um `/callback?...` de outra sessão é aceito (login CSRF) | `state` único por transação → `400 state invalido` |
| `redirect` | app aceita `redirect_uri` de `?ru=` | `http://localhost:3000/login?ru=http://localhost:4000/steal` manda o code ao sink **(exige** adicionar `http://localhost:4000/*` em *Valid redirect URIs* do cliente no Keycloak)**.** Sem isso, o Keycloak responde `Invalid parameter: redirect_uri` | redirect URI fixa + exata no provedor + PKCE |
| `leak` | token na URL + pixel para o sink | o terminal do sink registra o token no `Referer`; o log do app mostra o token sem máscara | token só na sessão, URL limpa, `Referrer-Policy: no-referrer`, log mascarado |
| `scope` | pede `offline_access` | a URL de autorização passa a pedir escopo extra | só `openid profile email` |
| `idor` | sem verificação de objeto | logada como `ana`, `GET /api/prontuarios/bruno` → **200** e vaza o prontuário de outro paciente | checagem do dono → `ana` só acessa o próprio `id`, senão **403** |

## 5. Ambiente real (Google)

O cliente de `../../oAuth2/google-oauth-express` usa o Google como IdP real. Com contas do
próprio grupo, pelo navegador: redirect URI não cadastrada → `redirect_uri_mismatch`; reuso
do mesmo `code` → `invalid_grant`; ausência de `state` é aceita pelo Google (a proteção é do
cliente). Testa-se apenas o cliente do grupo, não a infraestrutura do Google.

## Estrutura (modular)

```
src/
  app.js                 # bootstrap: sessão + monta OIDC e os routers
  config.js              # variáveis de ambiente e flags VULN
  oidc.js                # fluxo Authorization Code + PKCE (login/callback/logout)
  rbac.js                # auth + autorização vertical (papel) e de objeto
  db.js                  # dados clínicos fictícios em memória
  routes/
    consultas.js         # um router por recurso/modelo
    prontuarios.js
    receitas.js
    vacinacao.js
    admin.js
  sink.js                # "atacante": registra URL e Referer
keycloak/realm-lab.json  # realm reproduzível (cliente, papéis, usuários)
evidencias/              # saídas coletadas
```
