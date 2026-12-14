# Ferramentas de cobertura por stack

Prefira sempre o comando que o projeto já usa (scripts do `package.json`, `Makefile`, CI). Os comandos abaixo geram relatórios que `scripts/coverage_gaps.py` sabe ler.

## Sumário
- JavaScript / TypeScript
- Python
- Go
- Java / Kotlin
- C# / .NET
- Rust
- Ruby
- PHP
- Formatos de relatório

## JavaScript / TypeScript

| Runner | Comando | Relatório |
|---|---|---|
| Vitest | `npx vitest run --coverage --coverage.reporter=lcov --coverage.reporter=text` | `coverage/lcov.info` |
| Jest | `npx jest --coverage --coverageReporters=lcov --coverageReporters=text` | `coverage/lcov.info` |
| Mocha | `npx c8 --reporter=lcov --reporter=text mocha` (ou `nyc`) | `coverage/lcov.info` |
| node:test | `node --test --experimental-test-coverage --test-reporter=lcov --test-reporter-destination=lcov.info --test-reporter=spec --test-reporter-destination=stdout` | `lcov.info` (se sair vazio, rode sem passar pasta como argumento, ou passe um glob como `"test/**/*.test.js"`) |
| Playwright/Cypress | cobertura E2E exige instrumentação (istanbul); geralmente fora do escopo — foque em unit/integration |

Dependências de cobertura: Vitest → `@vitest/coverage-v8`; Mocha → `c8`. Use o gerenciador do lockfile (`pnpm-lock.yaml` → pnpm, `yarn.lock` → yarn, `bun.lockb` → bun, senão npm).

Lint: `npx eslint .` ou `npx biome check .`; tipos: `npx tsc --noEmit`.

## Python

| Runner | Comando | Relatório |
|---|---|---|
| pytest | `python -m pytest --cov=<pacote> --cov-branch --cov-report=xml --cov-report=term-missing` | `coverage.xml` (Cobertura) |
| unittest | `python -m coverage run --branch -m unittest discover && python -m coverage xml` | `coverage.xml` |

Dependências: `pytest-cov` (ou `coverage`). Respeite o ambiente do projeto: `poetry run`, `uv run`, `pipenv run`, `.venv`.
Lint: `ruff check .` (ou `flake8`); tipos: `mypy .` se configurado.

## Go

```bash
go test ./... -covermode=atomic -coverprofile=coverage.out
go tool cover -func=coverage.out   # resumo por função
```
Relatório: `coverage.out` (coverprofile). Lint: `go vet ./...`, `golangci-lint run` se existir.

## Java / Kotlin

- **Maven + JaCoCo:** `mvn -q verify jacoco:report` → `target/site/jacoco/jacoco.xml`. Se o plugin não estiver no `pom.xml`, `mvn org.jacoco:jacoco-maven-plugin:prepare-agent test org.jacoco:jacoco-maven-plugin:report`.
- **Gradle:** aplique o plugin `jacoco` e rode `./gradlew test jacocoTestReport` (habilite `xml.required = true`) → `build/reports/jacoco/test/jacocoTestReport.xml`. Kotlin também pode usar Kover: `./gradlew koverXmlReport`.

## C# / .NET

```bash
dotnet test --collect:"XPlat Code Coverage"
```
Relatório: `TestResults/<guid>/coverage.cobertura.xml` (Cobertura). Requer `coverlet.collector` no projeto de testes (template padrão já inclui).

## Rust

```bash
cargo llvm-cov --lcov --output-path lcov.info
```
(instalar `cargo-llvm-cov`) ou `cargo tarpaulin --out Lcov`. Lint: `cargo clippy`.

## Ruby

SimpleCov no `spec_helper`/`test_helper` com `SimpleCov::Formatter::LcovFormatter` (gem `simplecov-lcov`) → `coverage/lcov/*.lcov`. Ou `simplecov-cobertura`.

## PHP

```bash
XDEBUG_MODE=coverage vendor/bin/phpunit --coverage-cobertura coverage.xml
```
(ou `--coverage-clover`; prefira cobertura). Requer Xdebug ou PCOV.

## Formatos de relatório

| Formato | Reconhecido por |
|---|---|
| lcov | linhas `SF:`, `DA:`, `BRDA:`, `FN:` |
| Cobertura XML | raiz `<coverage>` com `<class filename=...>` |
| JaCoCo XML | raiz `<report>` com `<package>/<sourcefile>` |
| Go coverprofile | primeira linha `mode: set|count|atomic` |

Se o projeto só gera outro formato (clover, json), configure um dos acima — quase todas as ferramentas suportam lcov ou Cobertura.
