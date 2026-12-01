# Formulário de validação: contrato com o robô e roteiro de teste

Sistema de demonstração. Todos os dados são fictícios.

## 1. Rotas

| Rota | Método | O que faz |
|---|---|---|
| `/` | GET | Mostra o formulário |
| `/validar` | POST (campo `cpf`) | Chama o porteiro e mostra a decisão |
| `/saude` | GET | Responde `{"status": "ok"}` (o servidor está de pé) |

## 2. Contrato com o robô

O robô (Capítulo 6) localiza os elementos por estes ids. Mudar um id exige
mudar o robô e o arquivo `tests/test_contrato_robo.py`.

**Formulário (`GET /`)**

| Elemento | Seletor | Uso |
|---|---|---|
| Formulário | `#form-validacao` | Envia por POST para `/validar` |
| Campo do CPF | `#cpf` (name `cpf`) | O robô digita aqui |
| Botão | `#btn-validar` | O robô clica |

**Resultado (resposta do `POST /validar`)**

| Elemento | Seletor | Conteúdo |
|---|---|---|
| Bloco do resultado | `#resultado` | Atributos `data-status` e `data-desfecho` |
| Título | `#resultado-status` | O mesmo texto do status (`APROVADO`...) |
| Motivo | `#resultado-motivo` | Frase para humanos |
| Voltar | `#link-nova-consulta` | Leva de volta ao formulário |

**Valores possíveis**

| `data-status` | `data-desfecho` | HTTP |
|---|---|---|
| `APROVADO` | `APROVADO` | 200 |
| `REPROVADO` | `BLOQUEIO_EMPRESA` ou `EX_FUNCIONARIO_RECENTE` | 200 |
| `INVALIDO` | `CPF_INVALIDO` | 200 |
| `INDISPONIVEL` | (não existe) | 503 |

Regras para quem consome:

- Decisão de negócio (aprovado, reprovado, inválido) é sempre HTTP 200.
- 503 / `INDISPONIVEL` é falha técnica: **não é decisão**. O robô deve tentar de
  novo e, se continuar falhando, registrar erro. Nunca gravar "aprovado" nem
  "reprovado" nesse caso.
- O robô lê os atributos `data-*`, não as cores nem o texto visual.

## 3. Roteiro de teste manual

Pré-requisito: PostgreSQL ligado, seed aplicado e servidor no ar:
`python -m flask --app blocklist.webapp.app:create_app run --debug`

| # | O que fazer | Resultado esperado |
|---|---|---|
| 1 | Abrir `http://127.0.0.1:5000/` | Título, aviso de dados fictícios, cursor já no campo CPF |
| 2 | Digitar `529.982.247-25` e apertar **Enter** | Cartão vermelho: REPROVADO, bloqueio em 12/03/2024 |
| 3 | Clicar em **Nova consulta** | Volta ao formulário vazio |
| 4 | Digitar `52998224725` (sem pontos) | Mesmo resultado do passo 2 |
| 5 | `123.456.789-09` | REPROVADO por **bloqueio** (vence o ex-funcionário) |
| 6 | `135.792.468-28` | REPROVADO: ex-funcionário com 90 dias |
| 7 | `314.159.265-90` | Cartão verde: APROVADO (91 dias) |
| 8 | `987.654.321-00` | APROVADO (só a passagem mais recente conta) |
| 9 | `111.111.111-11` | Cartão amarelo: INVALIDO |
| 10 | Campo vazio, clicar em Validar | INVALIDO, sem erro na tela |
| 11 | Digitar `abc` | INVALIDO, sem erro na tela |
| 12 | Trocar o tema do sistema para escuro | Cartões legíveis nos dois temas |
| 13 | Parar o banco (ou `DB_HOST=localhost2` no `.env` e reiniciar o servidor) e validar | Cartão cinza "Serviço indisponível" |
| 14 | Restaurar o `.env`, reiniciar e validar de novo | Volta a funcionar |
| 15 | Procurar CPF inteiro nos logs (comando abaixo) | Nenhuma linha encontrada |

Comando do passo 15 (PowerShell, na raiz do projeto):

```powershell
Select-String -Path logs\blocklist.log -Pattern '(?<!\d)\d{11}(?!\d)|\d{3}\.\d{3}\.\d{3}-\d{2}'
```

## 4. O que mudaria em produção

- Autenticação: hoje qualquer pessoa na máquina acessa o formulário.
- Proteção CSRF nos formulários (por exemplo, Flask-WTF) e HTTPS.
- Servidor WSGI de verdade (waitress ou gunicorn) em vez do servidor de desenvolvimento, e `--debug` desligado.
- Limite de requisições por usuário e registro de auditoria de quem consultou o quê.
- Revisão jurídica e de segurança (LGPD): lista de bloqueio por CPF é dado pessoal.