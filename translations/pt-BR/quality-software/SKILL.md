---
name: quality-software
description: Avalia e melhora a qualidade de um projeto de software com foco principal em cobertura de testes — detecta a stack sozinho, roda lint e testes com cobertura, encontra as lacunas mais arriscadas, ESCREVE os testes que faltam (em paralelo quando o projeto é grande), verifica que passam, e entrega um relatório antes/depois com review e checagem mínima de segurança. Use sempre que o usuário falar em qualidade de código, cobertura de testes, coverage, "aumentar os testes", "o que está sem teste", testes faltando, preparar um projeto/PR para produção, auditoria de qualidade, ou pedir para "deixar o projeto mais confiável" — mesmo que não diga "cobertura" explicitamente. Funciona com qualquer linguagem (JS/TS, Python, Go, Java/Kotlin, C#, Rust, Ruby, PHP...).
---

# Quality Software

O objetivo é deixar o projeto **mensuravelmente** mais confiável: medir a cobertura, fechar as lacunas que importam com testes bons, provar que melhorou e relatar o resto.

Cobertura de linha é só um indicador. Um teste que executa uma linha sem verificar nada infla o número e não protege ninguém. Por isso esta skill trabalha com **comportamentos** (o checklist de cobertura) e usa o número só como guia e prova.

## Fluxo

Siga as etapas em ordem. Cada uma alimenta a próxima.

### 1. Escopo

Descubra o que avaliar:
- **Projeto inteiro** (padrão, quando o usuário não diz nada).
- **Só o diff / a branch atual** — se o usuário mencionar PR, branch, "minhas mudanças". Nesse caso priorize arquivos de `git diff --name-only <base>...HEAD`.
- **Um módulo/pasta** que o usuário citar.

### 2. Detectar a stack

```bash
python <skill-dir>/scripts/detect_stack.py <raiz-do-projeto>
```

Ele devolve JSON com, por projeto encontrado (monorepos têm vários): linguagem, gerenciador de pacotes, framework de teste, ferramenta de cobertura, linter, e **comandos sugeridos** para lint, teste e cobertura. Os comandos são um ponto de partida: confira nos scripts do projeto (`package.json` scripts, `Makefile`, `tox.ini`, CI em `.github/workflows`) — se o projeto já tem um comando de teste próprio, use o dele, porque é o que o time roda.

Se nada for detectado, leia `references/coverage-tools.md` e investigue manualmente.

### 3. Linha de base (antes de mudar qualquer coisa)

1. Rode o **lint** e guarde o resultado (não corrija tudo automaticamente — reporte; corrija só o que for trivial e seguro, como formatação, se o projeto já tiver formatter configurado).
2. Rode os **testes com cobertura** gerando um relatório legível por máquina (lcov, cobertura XML, JaCoCo XML ou Go coverprofile). Os comandos por stack estão em `references/coverage-tools.md`.
3. Anote: total de testes, falhas, cobertura de linhas e de branches.

Se a ferramenta de cobertura não estiver instalada, adicione-a como **dependência de desenvolvimento** (ex.: `pytest-cov`, `@vitest/coverage-v8`) e registre isso no relatório — é uma mudança no projeto e o usuário precisa saber.

Se **testes já falham antes** de você mexer, não esconda isso: registre quais falham e por quê (resumo), e meça a cobertura mesmo assim quando possível. Não "conserte" testes existentes alterando o que eles verificam.

### 4. Encontrar as lacunas

```bash
python <skill-dir>/scripts/coverage_gaps.py <relatorio> --root <raiz> --top 20
```

Formatos aceitos: lcov (`.info`), Cobertura XML, JaCoCo XML, Go coverprofile — detectado automaticamente. O script ranqueia arquivos por **risco**: linhas não cobertas × frequência de mudança no git (código que muda muito e não tem teste é onde os bugs nascem). Use `--json` para saída estruturada e `--exclude` para ignorar código gerado.

Depois, **leia o código** dos alvos do topo. O ranking diz onde olhar; o checklist diz o que testar. Descarte da lista o que não vale testar (código gerado, glue trivial, `main` que só monta dependências) e diga por quê no relatório.

### 5. Planejar com o checklist de cobertura

Leia `references/coverage-checklist.md`. Para cada unidade alvo (função/classe/endpoint), percorra o checklist e liste os **comportamentos** que precisam de teste: caminho feliz, bordas, erros, branches, estado, integrações. Isso vira o plano de testes — escrever a partir do checklist, e não das linhas vermelhas, é o que evita testes que só "passam por cima" do código.

### 6. Escrever os testes

Antes de escrever, olhe 2–3 testes existentes do projeto e **copie as convenções**: onde ficam os arquivos, nomes, framework de asserção, fixtures/factories, como mocks são feitos. Testes que parecem do próprio time são mantidos; testes com cara de estranho são apagados.

**Trabalho em paralelo.** Se houver 3 ou mais alvos independentes (módulos diferentes, que não compartilham arquivo de teste), divida o trabalho entre subagentes (ferramenta Agent), um por módulo ou grupo de módulos, todos disparados na mesma mensagem. Cada subagente recebe:
- o caminho do código-alvo e o plano de comportamentos daquele alvo;
- as convenções de teste do projeto (exemplo de um teste existente);
- o caminho de `references/coverage-checklist.md`;
- o comando para rodar **só os testes dele**;
- a regra: só cria/edita os próprios arquivos de teste, não altera código de produção, e devolve a lista de testes criados + qualquer bug suspeito.

Dois subagentes nunca escrevem no mesmo arquivo. Se não houver ferramenta de subagente, faça um alvo por vez.

**Regras para os testes:**
- Cada teste verifica um comportamento com asserções sobre o resultado — não apenas "não lançou erro".
- Determinísticos: nada de depender de hora atual, rede, ordem de execução ou aleatoriedade sem seed. Mocke relógio/rede/IO na fronteira.
- **Não altere código de produção para fazer um teste passar.** Se um teste revelar um bug real, mantenha o teste documentando o comportamento correto, marque-o como falha esperada da forma idiomática do framework (`xfail`, `it.fails`/`test.failing`, `t.Skip` com motivo, `@Disabled("bug: ...")`) e liste o bug no relatório. Corrigir é decisão do usuário.

### 7. Verificar

1. Rode a **suíte completa** com cobertura de novo. Todos os testes novos devem passar (exceto os marcados como bug).
2. Rode os testes novos **duas vezes** — se o resultado mudar, são instáveis (flaky): conserte ou remova.
3. Compare antes × depois com `coverage_gaps.py` no novo relatório.
4. **Opcional, para módulos críticos** (regras de negócio, cálculo de dinheiro, autenticação): rode teste de mutação para checar se os testes realmente detectam mudanças no código. Veja `references/mutation-testing.md`. Ofereça ao usuário se o projeto for grande — é lento.

### 8. Review e segurança mínima

- **Review rápido** dos arquivos com mais risco: complexidade alta, duplicação óbvia, tratamento de erro engolido, código morto. Liste, não reescreva.
- **Segurança mínima** — siga `references/security-minimal.md` (segredos no código, dependências vulneráveis conhecidas, poucos padrões perigosos). É uma triagem, não uma auditoria.

### 9. Relatório

Entregue no chat (e salve como `QUALITY_REPORT.md` na raiz do projeto se o usuário quiser um arquivo) usando este modelo:

```markdown
# Relatório de Qualidade — <projeto>

## Resumo
- Cobertura de linhas: X% → Y% (+Z pp)
- Cobertura de branches: X% → Y% (quando disponível)
- Testes: N antes → M depois (K novos), todos passando | F falhas pré-existentes
- Bugs encontrados pelos novos testes: B

## Testes adicionados
| Arquivo de teste | Alvo | Comportamentos cobertos |
|---|---|---|

## Bugs suspeitos
(teste que documenta, comportamento esperado × observado)

## Lacunas que ficaram
(o que não foi coberto e por quê: não vale a pena, precisa de infra, decisão do usuário)

## Lint e review
(problemas por gravidade: alta / média / baixa)

## Segurança (triagem mínima)
(achados ou "nada encontrado nos checks básicos")

## Mudanças no projeto além dos testes
(dependências de dev adicionadas, configs criadas)

## Próximos passos sugeridos
```

Seja honesto com os números: se a cobertura subiu pouco porque o que sobrou é código que não vale testar, diga isso — um número inflado com testes vazios é pior que um número baixo e real.

## Referências

| Arquivo | Quando ler |
|---|---|
| `references/coverage-tools.md` | Etapa 3 — comandos de teste/cobertura por stack e formatos de relatório |
| `references/coverage-checklist.md` | Etapas 5 e 6 — o que testar em cada unidade e como saber que o teste é bom |
| `references/mutation-testing.md` | Etapa 7, opcional — ferramentas de mutação por stack |
| `references/security-minimal.md` | Etapa 8 — triagem de segurança básica |
