# Teste de mutação (opcional)

Cobertura diz se o código **foi executado**. Mutação diz se os testes **perceberiam se ele estivesse errado**: a ferramenta faz pequenas alterações no código (troca `>` por `>=`, `+` por `-`, remove uma chamada) e roda os testes. Se nenhum teste falha, o "mutante sobreviveu" — há uma asserção faltando.

É lento (roda a suíte muitas vezes). Use só em módulos críticos e restrinja o escopo aos arquivos alvo.

| Stack | Ferramenta | Comando típico (escopo restrito) |
|---|---|---|
| JS/TS | StrykerJS | `npx stryker run --mutate "src/billing/**/*.ts"` (requer `@stryker-mutator/core` + runner do projeto) |
| Python | mutmut | `mutmut run --paths-to-mutate src/billing/` e `mutmut results` |
| Python | cosmic-ray | alternativa ao mutmut para projetos maiores |
| Java/Kotlin | PIT (pitest) | `mvn org.pitest:pitest-maven:mutationCoverage -DtargetClasses=com.app.billing.*` |
| Go | go-mutesting / gremlins | `gremlins unleash ./billing/...` |
| C# | Stryker.NET | `dotnet stryker --mutate "**/Billing/*.cs"` |
| Rust | cargo-mutants | `cargo mutants --file src/billing.rs` |
| Ruby | mutant | `bundle exec mutant run -- 'Billing*'` |
| PHP | Infection | `vendor/bin/infection --filter=src/Billing` |

## Como usar o resultado

1. Para cada mutante sobrevivente, leia o diff da mutação.
2. Pergunte: "um usuário perceberia essa diferença?" Se sim, falta um teste — escreva-o usando o checklist (geralmente é um caso de borda ou uma asserção ausente).
3. Se a mutação é equivalente (não muda o comportamento), ignore.
4. No relatório, informe o mutation score antes/depois dos módulos testados.

Não instale ferramenta de mutação sem o usuário concordar — é dependência nova e execução longa.
