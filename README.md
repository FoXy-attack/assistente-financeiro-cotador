# assistente-financeiro-cotador

Chat em português que responde sobre contas, saldos e transações de um **banco de teste**, dentro do cotador de planos de saúde. Ele ajuda o cliente a ver se a mensalidade cabe no orçamento na hora da decisão.

> ⚠️ Todos os dados são **fictícios**. A Plaid Sandbox é só um laboratório e não representa o Open Finance brasileiro, que em produção exige consentimento e segurança.

**App publicado:** https://bolso-saude-em-equilibrio.lovable.app

## 1. Onde o cliente já está

O cliente está no **cotador de planos de saúde**, comparando mensalidades. O assistente aparece ali e responde:

| Pergunta | De onde vem o dado |
|---|---|
| Qual é o meu saldo? | contas (formato `accounts/balance` da Plaid) |
| Gastos por categoria | transações (formato `transactions` da Plaid) |
| Últimas transações | transações |
| Qual plano de saúde cabe? | renda − gastos, comparada à mensalidade de 3 planos de exemplo |
| Por que o cartão aparece como dívida? | contas de crédito: saldo é o que se deve |

Na Plaid, **valor positivo é saída** e negativo é entrada. O app segue essa regra.

**Etapa 1:** [index.html](index.html) com dados fictícios de [dados_ficticios.json](dados_ficticios.json). Funciona em hospedagem estática (ex.: Lovable), sem chaves.

**Etapa 2 (backend):** [server.py](server.py) guarda as chaves da Plaid **só no servidor**. O navegador chama `GET /api/dados` e nunca vê o Client ID nem o secret.

```
navegador ──/api/dados──▶ server.py ──(chaves no .env)──▶ Plaid Sandbox
                              └─ sem chaves ou com erro ──▶ dados_ficticios.json
```

### Rodar localmente (Python 3, sem instalar dependências)

```powershell
copy .env.example .env   # edite o .env com as chaves de Sandbox
python server.py         # abre em http://localhost:8000
```

Sem `.env`, o servidor roda com os dados locais. Com as chaves, ele cria um banco de teste (First Platypus Bank), troca o token, lê saldos e transações dos últimos 30 dias e guarda o resultado 10 minutos em memória. O servidor serve só `index.html` e `dados_ficticios.json`, então `.env` e `server.py` nunca saem pela rede. O `.env` está no [.gitignore](.gitignore).

> Para publicar com a Etapa 2, hospede o `server.py` num serviço que rode Python e configure as chaves como variáveis de ambiente do serviço. O Lovable sozinho serve só a Etapa 1.

## 2. Configurar os servidores MCP

**Pluggy** (documentação da integração brasileira, sem chave): adicione na sua IA (ex.: Codex) um servidor *Streamable HTTP* com a URL `https://mcp.pluggy.ai/mcp`. Confira com `/mcp` e peça: "explique o que é um Item, com as fontes".

**Plaid** (dados fictícios de Sandbox):
1. Em Developers → Keys, copie o *Client ID* e o *secret* de **Sandbox**.
2. Instale o `uv`.
3. Adicione o servidor `mcp-server-plaid`, tipo **STDIO**, com o caminho do `uvx` no comando e as variáveis de ambiente `PLAID_CLIENT_ID` e `PLAID_SECRET`.
4. Crie um Item de teste, leia contas, saldos e transações e peça tabelas com três padrões de gasto.

🔒 Nunca versione nem mostre em print o Client ID, o secret ou qualquer token.

## 3. Prompt enviado ao Lovable e ajustes

O prompt está em [prompt-lovable.md](prompt-lovable.md), no formato OpenSpec (Por quê, O que muda, Requisitos com cenários, Dados de teste, Regras e Fora de escopo). Foi enviado primeiro no modo chat, para tirar as dúvidas, e depois para construir. Ele pede só a Etapa 1; o backend ficou fora de escopo de propósito.

**Ajustes depois do Lovable:** o Lovable seguiu a especificação e acrescentou por conta própria duas coisas: duas linhas de total na tabela de saldo (disponível e disponível menos a dívida do cartão) e um "digitando" antes de cada resposta. Mantive as duas. Conferi no app as respostas de saldo, gastos, transações e plano que cabe, com os mesmos números do prompt (sobra de R$ 600,40).

> Nota: este repositório guarda a minha versão do chat (`index.html` + `server.py`) e o prompt usado. O código gerado pelo Lovable não foi exportado para cá, porque a integração de código com o GitHub não estava disponível na conta gratuita do Lovable.

**Ajustes de robustez no `index.html`** (para dados reais da Plaid Sandbox): transações ordenadas da mais recente para a mais antiga (a Plaid devolve em ordem variável), transferências entre contas fora do cálculo de renda e gasto, texto vindo da API escapado antes de entrar no HTML, e mensagem própria quando a sobra é zero ou negativa (sem dividir por zero).

## 4. Melhoria escolhida

**Backend com as chaves só no servidor** (Etapa 2 da especificação): `server.py`, com reserva automática para os dados fictícios locais.

## Evidências

Print da conversa no app publicado, sem nenhuma chave: [app-publicado.jpg](app-publicado.jpg).

**Status do MCP:** a configuração dos servidores da Pluggy e da Plaid está documentada na seção 2. O app publicado não depende do MCP: ele usa dados locais (Etapa 1) e, com chaves, o backend chama a API da Plaid Sandbox direto (Etapa 2). Os prints das tabelas feitas pela IA via MCP serão adicionados a este repositório assim que os servidores forem conectados.

## Caminho de uma pergunta

`pergunta → intenção reconhecida → dados (contas/transações) → cálculo → resposta em tabela`.
Na Etapa 2, o passo "dados" é uma chamada do `server.py` à API da Plaid Sandbox, com as chaves só no servidor. O servidor MCP `mcp-server-plaid` foi usado na IA para explorar os mesmos dados; o backend chama os endpoints equivalentes da API (`/accounts/balance/get`, `/transactions/get`).
