# Modelo de repasse de implementação

O repasse é escrito **para o Claude**, não para o usuário: é a especificação a partir da qual o Claude implementa, nesta sessão ou num subagente. Ele precisa ser completo o bastante para que quem o lê nunca tenha que adivinhar uma decisão que o usuário tomou.

Mantenha todas as seções; escreva "Nenhum" / "Sem mudança" onde não se aplicar, para que quem implementa saiba que o ponto foi considerado.

```markdown
## Repasse de implementação: <nome da feature>

**Objetivo:** <1–2 frases: o que a feature faz, para quem e por quê.>

**Decisões (tomadas pelo usuário — não mude sem perguntar):**
| # | Decisão | Fonte |
|---|---|---|
| D1 | <decisão, nos termos do usuário> | Pedido do usuário / Resposta do usuário (P1) / Código existente (`caminho`) / Decidido pelo Claude a pedido do usuário |

**Regras de comportamento:**
1. <Regra testável: quem, quando, o que acontece.>
2. <Regra de caso de borda ou de falha.>

**Contrato da API:** <Endpoints/eventos/funções: requisição, resposta, erros, autenticação. Ou "Sem mudança na API.">

**Modelo de dados:** <Entidades e campos novos/alterados, restrições, migração dos dados existentes. Ou "Sem mudança no modelo de dados.">

**Fora do escopo:** <O que não construir.>

**Critérios de aceite (→ testes):**
- CA1 (regra 1): Dado <estado>, quando <ação>, então <resultado observável>.
- CA2 (regra 2): …

**Código a mexer:** <Arquivos, modelos, módulos encontrados na etapa 1. Ou "Módulo novo".>

**Escolhas do Claude:** <O que o Claude resolveu sem perguntar, cada item com um motivo curto. Marque como **comportamento** as decisões de comportamento menores que sobraram depois das perguntas (e mencione-as ao usuário ao apresentar o repasse); o resto são detalhes de implementação (nomes, estrutura interna, bibliotecas que não afetam o contrato). Nunca decisões estruturais, de modelo de dados ou de contrato público. Preencha também durante a implementação.>

**Pare e pergunte se:** surgir uma decisão nova que mude comportamento, contrato, modelo de dados ou verificação — principalmente onde o código roda, onde os dados ficam, síncrono × segundo plano, ou adicionar um serviço de terceiros.
```

## Regras

- Toda regra de comportamento tem pelo menos um critério de aceite, e todo critério referencia a regra que prova.
- Critérios de aceite descrevem resultados observáveis (uma resposta, um registro salvo, uma mensagem na tela), não passos de implementação.
- As decisões mantêm a fonte, para ficar claro quais escolhas foram do usuário.
- Use os nomes reais do código.

## Exemplo

```markdown
## Repasse de implementação: Importação de clientes por CSV

**Objetivo:** Permitir que admins da conta importem clientes de um arquivo CSV, para que equipes migrando de planilhas não cadastrem clientes um a um.

**Decisões (tomadas pelo usuário — não mude sem perguntar):**
| # | Decisão | Fonte |
|---|---|---|
| D1 | Só admins da conta podem importar | Pedido do usuário |
| D2 | A importação roda de forma síncrona na requisição, limitada a 5.000 linhas por arquivo | Resposta do usuário (P1) |
| D3 | Linhas inválidas: importar as válidas e devolver um relatório das rejeitadas | Resposta do usuário (P2) |
| D4 | Cliente existente com o mesmo e-mail é atualizado, não duplicado | Resposta do usuário (P3) |
| D5 | Usa o modelo `Customer` existente e o middleware `requireRole('admin')` | Código existente (`src/models/customer.ts`) |

**Regras de comportamento:**
1. Um admin da conta envia um CSV com as colunas `name`, `email`, `phone` (phone opcional).
2. Linhas sem nome ou com e-mail inválido são rejeitadas; todas as outras são importadas.
3. Se já existir na conta um cliente com o mesmo e-mail (sem diferenciar maiúsculas), o nome e o telefone dele são atualizados.
4. Arquivos com mais de 5.000 linhas são rejeitados antes de qualquer linha ser processada.
5. Quem não é admin não pode importar.

**Contrato da API:** `POST /api/customers/import` (multipart, campo `file`), só admin.
- 200 → `{ "created": n, "updated": n, "rejected": [{ "row": 7, "reason": "invalid email" }] }`
- 400 `FILE_TOO_LARGE` (> 5.000 linhas) · 400 `INVALID_CSV` (faltam colunas obrigatórias) · 403 para quem não é admin.

**Modelo de dados:** Nenhuma entidade nova. Índice único em `(account_id, lower(email))` na tabela `customers`; a migração antes reporta os duplicados existentes.

**Fora do escopo:** Outras entidades; importações agendadas; arquivos Excel.

**Critérios de aceite (→ testes):**
- CA1 (regras 1, 2): Dado um CSV com 3 linhas válidas e 1 linha com e-mail inválido, quando um admin o importa, então existem 3 clientes e a resposta lista a 4ª linha como rejeitada com "invalid email".
- CA2 (regra 3): Dado um cliente `Ana@x.com`, quando uma linha com `ana@x.com` e um telefone novo é importada, então continua existindo um único cliente e o telefone dele é atualizado.
- CA3 (regra 4): Dado um arquivo com 5.001 linhas, quando importado, então a resposta é 400 `FILE_TOO_LARGE` e nenhum cliente é criado.
- CA4 (regra 5): Dado um usuário que não é admin, quando ele chama o endpoint, então a resposta é 403.

**Código a mexer:** `src/routes/customers.ts`, `src/models/customer.ts`, novo `src/services/customerImport.ts`, migração em `db/migrations/`.

**Escolhas do Claude:** Leitura do CSV com o pacote `csv-parse`, que já está no `package.json`; uma transação de banco por arquivo.

**Pare e pergunte se:** surgir uma decisão nova que mude comportamento, contrato, modelo de dados ou verificação.
```
