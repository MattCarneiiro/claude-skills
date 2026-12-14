# Checklist de cobertura

Use para cada unidade alvo (função, método, classe, endpoint, componente). O objetivo é listar **comportamentos** a testar — não linhas. Nem todo item se aplica a toda unidade; pule o que não fizer sentido, mas pule conscientemente.

## A. Mapear a unidade

Antes de testar, responda (mentalmente ou no plano):
- O que entra? (parâmetros, estado, dependências externas)
- O que sai? (retorno, efeitos colaterais, exceções, eventos, escrita em banco/arquivo)
- Quais decisões ela toma? (cada `if`, `switch`, `?:`, `&&`/`||`, `try/catch`, early return, loop)
- Quem depende dela? (unidades muito usadas merecem mais rigor)

## B. Comportamentos a cobrir

### 1. Caminho feliz
- [ ] Entrada típica produz a saída esperada (com asserção no valor, não só "não falhou").
- [ ] Se há efeitos colaterais, verifique que aconteceram (chamada feita, registro salvo, evento emitido).

### 2. Branches e decisões
- [ ] Cada ramo de cada `if`/`switch` tem pelo menos um teste — inclusive o `else` implícito.
- [ ] Condições compostas (`a && b`, `a || b`): teste os casos em que cada parte decide o resultado.
- [ ] Early returns / guard clauses.
- [ ] Valor padrão do `switch`/`match`.

### 3. Valores de borda
- [ ] Vazio: string `""`, lista `[]`, mapa `{}`, `null`/`None`/`undefined`/`nil`, zero.
- [ ] Limites: mínimo, máximo, logo antes e logo depois de cada limiar (`>=` vs `>` é onde mora o bug).
- [ ] Um elemento vs. vários.
- [ ] Números: negativo, zero, decimal, muito grande, arredondamento (dinheiro!).
- [ ] Texto: Unicode/acentos, espaços nas pontas, maiúsculas/minúsculas, muito longo.
- [ ] Datas: fuso horário, virada de mês/ano, ano bissexto, horário de verão.

### 4. Erros e entradas inválidas
- [ ] Entrada inválida gera o erro certo (tipo e mensagem relevante), não um crash genérico.
- [ ] Falha de dependência (rede, banco, arquivo, API) é tratada como o código promete: retry, fallback, erro propagado.
- [ ] `catch` que engole erro: existe teste mostrando o que acontece?
- [ ] Recursos são liberados mesmo com erro (arquivos, conexões, locks).

### 5. Estado e ordem
- [ ] Chamar duas vezes (idempotência, quando prometida).
- [ ] Ordem diferente de operações, quando o objeto tem estado.
- [ ] Estado inicial vs. estado após uso.
- [ ] Concorrência, se a unidade é usada em paralelo (condições de corrida, async sem await).

### 6. Contratos e integrações
- [ ] Endpoints/handlers: status codes de sucesso e de erro, validação do payload, autenticação/autorização (acesso negado é um comportamento!).
- [ ] Serialização ida e volta (objeto → JSON → objeto).
- [ ] Componentes de UI: renderiza estados de carregando / vazio / erro / com dados; interações principais.

### 7. Regressão
- [ ] Bugs já corrigidos (ver `git log --grep fix`) têm teste que impediria a volta?

## C. Priorização

Quando o tempo é limitado, nesta ordem:
1. Lógica de negócio e cálculos (dinheiro, permissões, regras).
2. Código que mudou muito recentemente (o ranking de `coverage_gaps.py` já pondera isso).
3. Tratamento de erros em fronteiras (IO, rede, entrada do usuário).
4. Utilitários muito reutilizados.
5. Por último: getters/setters, glue, código gerado — geralmente não vale.

## D. O teste é bom?

Antes de considerar um teste pronto:
- [ ] **Falharia se o código quebrasse?** Mentalmente, inverta uma condição ou troque um `+` por `-` no código: algum teste pega? Se não, a asserção está fraca. (Teste de mutação automatiza esta pergunta.)
- [ ] Testa comportamento observável, não detalhe de implementação (não quebra em refatoração legítima).
- [ ] Um motivo para falhar por teste; o nome diz o comportamento (`retorna_zero_quando_carrinho_vazio`, `"rejects expired token"`).
- [ ] Determinístico: sem hora real, rede real, aleatoriedade sem seed ou dependência de ordem.
- [ ] Mocks só na fronteira (rede, relógio, banco externo). Mockar a própria unidade testada é um sinal de teste inútil.
- [ ] Arrange / Act / Assert visíveis; dados de teste mínimos e legíveis.
- [ ] Segue as convenções dos testes que o projeto já tem.
