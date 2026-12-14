---
name: feature-brief
description: Transforma a ideia de uma feature num repasse de implementação preciso por meio de uma conversa curta — encontra as lacunas no que foi dito, faz ao usuário perguntas específicas e neutras, uma de cada vez (em geral no máximo três; decisões estruturais, como onde o código roda ou onde os dados ficam, são sempre do usuário), registra cada decisão, depois entrega ao Claude uma especificação estruturada e a implementa. Use sempre que o usuário rodar /feature-brief, quiser definir, delimitar ou planejar uma feature antes de construí-la, disser "vamos pensar nessa feature", "o que precisamos decidir antes de implementar X", ou descrever uma feature nova de forma solta enquanto ainda estão em aberto os detalhes que mudam como ela deve ser construída — mesmo que não diga "brief".
---

# Feature Brief

Uma conversa curta que transforma as decisões do usuário num repasse que o Claude consegue implementar sem adivinhar. **O usuário define o comportamento e toma as decisões; você encontra o que não foi decidido, pergunta de forma neutra, registra as respostas e depois constrói exatamente isso.**

Duas coisas fazem esta skill funcionar:
- **As perguntas que ela não faz.** Cada pergunta custa a atenção do usuário, então precisa resolver algo que muda o comportamento, o contrato da API, o modelo de dados ou a forma de verificar a entrega. Todo o resto já foi respondido, pode ser respondido pelo código ou é detalhe de implementação.
- **Sem viés.** O usuário quer tomar as decisões importantes ele mesmo, não carimbar as suas. Apresente as opções de forma equilibrada e nunca conduza.

## Fluxo

### 1. Reunir o que já está decidido

Antes de perguntar qualquer coisa:
- Leia o pedido do usuário e extraia todas as decisões que ele já contém — explícitas ("só admins podem exportar") e claramente implícitas.
- Se estiver num código, olhe o que a feature toca: modelos, endpoints, permissões, validações, padrões existentes, testes. O código responde muitas perguntas ("como os IDs são gerados?", "que autenticação os endpoints usam?") e ancora o resto em nomes reais. Passe os olhos, não audite.

### 2. Encontrar as lacunas

Percorra as quatro dimensões de `references/gap-checklist.md`:

1. **Comportamento** — o que a feature faz, para quem, regras, casos de borda, tratamento de falhas.
2. **Contrato da API** — entradas, saídas, erros, endpoints/eventos/assinaturas de funções, compatibilidade.
3. **Modelo de dados** — entidades e campos novos ou alterados, restrições, migrações, retenção.
4. **Verificação** — como vamos saber que está pronto e correto.

Para cada lacuna, aplique o **filtro**: *as respostas possíveis mudariam o comportamento, o contrato da API, o modelo de dados ou a forma de verificar a entrega?* Se não, não é uma pergunta — é um detalhe de implementação que você pode resolver enquanto constrói.

**Decisões estruturais são sempre do usuário.** Onde o código roda (servidor ou dispositivo/app do usuário), onde os dados ficam (local, nuvem, qual armazenamento), processamento síncrono × em segundo plano, construir algo × usar um serviço ou biblioteca de terceiros, estender um componente existente × criar um novo, tempo real × polling, só online × suporte offline — se uma delas estiver em aberto, vira pergunta. Nunca resolva com um padrão, nem um "seguro".

Ordene as lacunas que passam pelo filtro: decisões estruturais primeiro, depois o que muda o modelo de dados ou um contrato público, depois o fluxo principal, depois o escopo.

### 3. Perguntar — uma pergunta neutra por vez, em geral no máximo três

- **Uma pergunta por mensagem.** Espere a resposta; ela muitas vezes resolve ou muda a próxima pergunta.
- **Em geral no máximo três perguntas por feature.** Se mais de três lacunas realmente mudariam o que vai ser construído, a feature provavelmente é grande demais: avise o usuário e ofereça dividi-la, ou pergunte se deve continuar com mais perguntas.
- **Já foi respondido? Não pergunte.** Se a mensagem do usuário, uma resposta anterior ou o código resolvem a lacuna, registre a decisão com a fonte e siga. Nunca peça ao usuário para confirmar o que ele acabou de dizer.
- **Pergunte sem viés:**
  - Diga o que a pergunta decide e por que importa, em termos neutros ("Isto decide onde o PDF é gerado, o que afeta…").
  - Ofereça 2–4 opções. Para **cada** opção, use a mesma estrutura — o que significa, o que facilita, o que custa — com tamanho e nível de detalhe parecidos.
  - Nada de "recomendado", "(padrão)", opção listada primeiro porque você prefere, ou palavras carregadas ("simples", "robusto", "só", "moderno") em um lado só. Ordene as opções por um critério neutro (ex.: a ordem em que aparecem no fluxo, ou alfabética).
  - Sempre deixe espaço para uma resposta livre.
  - Se houver uma ferramenta de pergunta estruturada (ex.: AskUserQuestion), use-a com uma única pergunta e **sem** marcar nenhuma opção como recomendada, mesmo que a ferramenta sugira isso.
- **Registre cada resposta na hora**, nos termos do usuário. Uma lacuna nova aberta por uma resposta compete pelo limite restante; não é perguntada automaticamente.
- **Lacunas que passam pelo filtro mas ficam de fora do limite nunca são decididas em silêncio.** Uma lacuna de comportamento menor que sobrar depois das perguntas (ex.: "avisar só na primeira mudança para enviado") pode ser resolvida por você, mas vai no repasse em "Escolhas do Claude", marcada como **comportamento**, e você as menciona em uma linha ao apresentar o repasse, para o usuário poder vetar. Lacunas estruturais, de modelo de dados ou de contrato público nunca são resolvidas assim — pergunte, ou ofereça dividir a feature.
- **Se o usuário delegar** ("decide você", "pula"), tome a decisão, registre como *decidido pelo Claude a pedido do usuário* com o motivo, e siga. Decisões estruturais só podem ser delegadas explicitamente — não deduza isso.

Uma pergunta com viés × uma neutra:

> ❌ "Geramos o PDF no servidor *(recomendado — mais seguro e consistente)* ou no navegador?"
>
> ✅ "Onde o PDF deve ser gerado? Isto decide o que roda no servidor e quais dados o app baixa.
> **(a) No servidor** — o mesmo resultado para todo usuário e dispositivo, os dados ficam no servidor; aumenta a carga do servidor e adiciona uma biblioteca de PDF ao backend.
> **(b) No app/navegador do usuário** — sem carga no servidor, usa os dados que já estão na tela; o resultado pode variar por dispositivo e o app fica maior.
> Ou descreva outra abordagem."

### 4. Repassar ao Claude e implementar

Você não escreve um documento para o usuário. Quando as perguntas estiverem resolvidas, escreva o **repasse de implementação** — uma especificação estruturada dirigida ao Claude, seguindo `references/handoff-template.md` — e implemente-a nesta sessão.

- Coloque o repasse na conversa como um único bloco, para que ele fique no contexto durante toda a implementação (e o usuário possa dar uma olhada e interromper se algo estiver errado). Se o trabalho for dividido entre subagentes, entregue o repasse a cada um, não uma paráfrase.
- Antes de codar, transforme os critérios de aceite do repasse no plano de testes.
- **Construa exatamente o que foi decidido.** Se a implementação revelar uma decisão nova que passa pelo filtro — principalmente uma estrutural — pare e pergunte ao usuário, no mesmo formato neutro, em vez de escolher em silêncio. Acrescente a resposta às decisões.
- Detalhes de implementação que você resolveu sozinho (nomes, estrutura interna, bibliotecas que não afetam o contrato) vão na lista "Escolhas do Claude" do repasse, para ficarem visíveis.
- Ao terminar, relate com base nos critérios de aceite: quais passam, quais não puderam ser verificados e por quê.

## Referências

| Arquivo | Quando ler |
|---|---|
| `references/gap-checklist.md` | Etapa 2 — o que procurar em cada dimensão, o filtro, decisões estruturais e como perguntar sem viés |
| `references/handoff-template.md` | Etapa 4 — a estrutura do repasse, com um exemplo |
