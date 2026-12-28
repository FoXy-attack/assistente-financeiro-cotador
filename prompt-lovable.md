# Prompt para o Lovable (formato OpenSpec)

> Mande primeiro no **modo chat** do Lovable, para ele tirar as dúvidas, e só depois peça para construir.
> Substitua `[SEU NOME]` antes de enviar.

---

## Por quê

Quem compara planos de saúde decide pela mensalidade, mas não sabe se ela cabe no próprio orçamento. O assistente leva o banco até onde o cliente já está, o cotador de planos de saúde de [SEU NOME], e responde em português, com linguagem simples, sobre contas, saldos e gastos de um banco de teste.

## O que muda

Criar um web app de uma página, em formato de chat, em português do Brasil, para celular primeiro. Ele é o "assistente financeiro" do cotador.

## Requisitos

### Requisito: Aviso de dados fictícios
O app SEMPRE mostra, fixo no topo e visível sem rolar, o aviso: "Dados fictícios. Banco de teste (estilo Plaid Sandbox). Nada aqui é de uma conta real nem Open Finance de verdade."

#### Cenário: abrir o app
- QUANDO a pessoa abre o app
- ENTÃO vê o aviso e a mensagem de boas-vindas do assistente

### Requisito: Perguntas sugeridas
O app mostra botões de atalho acima do campo de texto: "Qual é o meu saldo?", "Gastos por categoria", "Últimas transações", "Qual plano de saúde cabe?", "Por que o cartão aparece como dívida?".

### Requisito: Saldo
#### Cenário: perguntar o saldo
- QUANDO a pessoa pergunta pelo saldo
- ENTÃO o assistente responde com uma tabela de contas (Conta corrente R$ 3.250,40; Poupança R$ 8.120,00; Cartão de crédito R$ 1.480,75)
- E mostra o cartão como DÍVIDA ("− R$ 1.480,75"), explicando que em conta de crédito o saldo é o que se deve

### Requisito: Gastos por categoria
Convenção da Plaid: valor POSITIVO é saída, NEGATIVO é entrada.
#### Cenário: perguntar onde gastou
- QUANDO a pessoa pergunta por gastos ou categorias
- ENTÃO o assistente mostra uma tabela com categoria, total e percentual, ordenada do maior para o menor, e o total de gastos e a renda

### Requisito: Últimas transações
#### Cenário: pedir extrato
- QUANDO a pessoa pede as últimas transações
- ENTÃO o assistente mostra as 8 mais recentes (data, descrição, valor), com "−" nas saídas e "+" nas entradas

### Requisito: Plano de saúde que cabe
#### Cenário: pergunta sobre plano
- QUANDO a pessoa pergunta se um plano cabe no orçamento
- ENTÃO o assistente calcula sobra = renda − gastos
- E compara com três planos de exemplo (Essencial R$ 280, Conforto R$ 450, Premium R$ 720) mostrando o percentual da sobra
- E lembra a regra de bolso de não passar de cerca de 30% da sobra livre
- E avisa que é exemplo educativo e não recomendação financeira

### Requisito: Pergunta fora do escopo
Se não entender, o assistente lista o que sabe responder (saldo, gastos por categoria, transações, plano que cabe).

## Dados de teste (fixos no front-end, ETAPA 1)

Contas: Conta corrente (depository, 3250.40), Poupança (depository, 8120.00), Cartão de crédito (credit, 1480.75).
Transações (data, descrição, categoria, valor): 
02/12 Salário (fictício) Renda −4800; 03/12 Aluguel Moradia 1500; 05/12 Supermercado Alimentação 620.30; 07/12 Restaurante Alimentação 148.90; 09/12 Aplicativo de transporte Transporte 96.40; 10/12 Streaming Lazer 55.90; 12/12 Farmácia Saúde 187.50; 15/12 Conta de luz Moradia 210.00; 18/12 Consulta particular Saúde 350.00; 20/12 Combustível Transporte 240.00; 22/12 Supermercado Alimentação 410.60; 24/12 Compras de Natal Lazer 380.00.

## Regras e segurança

- Nenhuma chave, token ou senha no código do front-end.
- Valores em reais (pt-BR). Não pedir login nem dados pessoais.
- Visual limpo, verde-azulado, bolhas de chat, tabelas legíveis no celular.

## Fora de escopo (ETAPA 2, depois)

Backend que consulta a Plaid Sandbox com as chaves só no servidor (`GET /api/dados`). Não implementar agora.
