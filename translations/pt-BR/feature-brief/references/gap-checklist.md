# Checklist de lacunas

Use para encontrar o que ainda não foi decidido. A maioria dos itens já estará respondida pelo pedido, pelo código ou pelo bom senso — esses viram decisões registradas, não perguntas.

## O filtro

Uma lacuna vira **pergunta** só se as respostas plausíveis levarem a um(a) diferente:
- **comportamento** — o que o usuário vê ou o que o sistema faz;
- **contrato da API** — o que quem chama envia, recebe ou precisa tratar;
- **modelo de dados** — o que é guardado, como e por quanto tempo;
- **verificação** — quais são os critérios de aceite.

Se todas as respostas plausíveis levam ao mesmo resultado, não é pergunta. Se a resposta é barata de mudar depois (texto de interface, mensagem de log, nome de função interna), é detalhe de implementação: o Claude resolve enquanto constrói e lista em "Escolhas do Claude" no repasse.

**Pergunte se** → a lacuna passa pelo filtro **e** não pode ser respondida pelo pedido, por uma resposta anterior ou pelo código.

## Decisões estruturais — sempre do usuário

Elas moldam a arquitetura do projeto e são caras de reverter. Quando uma está em aberto, é sempre perguntada — nunca resolvida com um padrão:
- **Onde o código roda:** servidor, dispositivo/app/navegador do usuário, função de borda (edge), worker em segundo plano.
- **Onde os dados ficam:** armazenamento local, o banco existente, um armazenamento novo, um serviço de terceiros; o que vai para cache e onde.
- **Modelo de processamento:** síncrono na requisição × job/fila em segundo plano; push em tempo real × polling.
- **Construir × contratar:** implementar × um serviço de terceiros ou uma biblioteca nova que passa a fazer parte do contrato ou da arquitetura.
- **Posicionamento:** estender um componente/serviço existente × criar um novo.
- **Conectividade:** só online × suporte offline e sincronização.
- **Dono dos dados:** por usuário, por conta/tenant, global.

## 1. Comportamento

- Quem pode usar? Quais papéis, planos, tenants — e o que os outros veem?
- O que dispara? Uma ação do usuário, um agendamento, um evento, uma chamada de API?
- O fluxo principal, passo a passo — algum passo é ambíguo?
- Limites: tamanhos máximos, taxas, quantidades, janelas de tempo.
- Casos de borda: estados vazios, duplicados, edições concorrentes, falha parcial, novas tentativas.
- O que acontece em caso de falha — e o que o usuário vê?
- Interação com features existentes: muda, substitui ou conflita com algo?
- É reversível? (desfazer, cancelar, excluir, estornar)
- Notificações ou efeitos colaterais (e-mails, webhooks, logs de auditoria).

## 2. Contrato da API

- Endpoints, eventos, comandos ou funções públicas novos ou alterados.
- Entradas: campos obrigatórios × opcionais, formatos, regras de validação.
- Saídas: formato, paginação, ordenação, o que vem incluído.
- Erros: quais casos, quais códigos/tipos, o que quem chama pode fazer.
- Síncrono ou assíncrono? (resposta imediata × job + status/callback)
- Idempotência para requisições repetidas.
- Compatibilidade: quem usa o contrato atual, e isso os quebra? Versionamento?
- Autenticação: quem pode chamar, e com qual permissão.

## 3. Modelo de dados

- Entidades novas, ou campos novos em entidades existentes? Nomes e tipos.
- Restrições: unicidade, campos obrigatórios, faixas válidas, relacionamentos, cascata na exclusão.
- Fonte da verdade: guardado, calculado na hora ou em cache?
- Migração dos dados existentes: preenchimento retroativo, padrão para registros antigos, indisponibilidade.
- Histórico: guardamos valores anteriores ou trilha de auditoria?
- Retenção e exclusão: por quanto tempo, e o que acontece quando o usuário/conta é excluído (privacidade).
- Volume: o crescimento esperado exige índice ou arquivamento?

## 4. Verificação

- Como é o "pronto" do ponto de vista do usuário?
- Quais critérios de aceite provam cada regra de comportamento? (Dado / Quando / Então)
- Quais casos de borda precisam de testes?
- Requisitos não funcionais que de fato serão verificados: metas de desempenho, limites, acessibilidade, segurança.
- Lançamento: feature flag, liberação gradual, métricas ou logs que mostram que funciona em produção.

## Ordenando as lacunas que passam pelo filtro

Pergunte primeiro sobre:
1. **decisões estruturais** (acima);
2. o que muda o **modelo de dados** ou um **contrato público** (caro de mudar depois do lançamento);
3. o que muda o fluxo principal;
4. o que decide o escopo (um "sim" pode dobrar o trabalho).

Se sobrarem mais de umas três lacunas, a feature provavelmente é grande demais — ofereça dividi-la, ou pergunte ao usuário se deve continuar.

## Perguntando sem viés

Quem toma essas decisões é o usuário. A função da pergunta é deixar a escolha clara, não conduzir a uma resposta.

- Uma decisão por pergunta.
- Diga o que ela decide, de forma neutra: "Isto decide onde… e afeta…".
- 2–4 opções. Dê a **todas** a mesma estrutura — o que significa, o que facilita, o que custa — com tamanho e detalhe parecidos.
- Ordene as opções por um critério neutro (ordem no fluxo, alfabética), nunca por preferência.
- Nada de rótulos como "recomendado", "padrão", "o normal", "boa prática". Nada de palavras avaliativas em um lado só ("simples", "robusto", "só", "moderno", "exagero").
- Não antecipe a resposta na explicação ("como segurança importa, …").
- Deixe espaço para uma resposta livre.
- Use os termos do domínio e do código, não termos genéricos.
- Confira antes de enviar: se alguém lesse só esta pergunta, conseguiria dizer qual opção você prefere? Se sim, reescreva.
