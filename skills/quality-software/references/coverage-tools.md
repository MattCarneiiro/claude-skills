# Coverage tools by stack

Always prefer the command the project already uses (`package.json` scripts, `Makefile`, CI). The commands below produce reports that `scripts/coverage_gaps.py` can read.

## Contents
- JavaScript / TypeScript
- Python
- Go
- Java / Kotlin
- C# / .NET
- Rust
- Ruby
- PHP
- Report formats

## JavaScript / TypeScript

| Runner | Command | Report |
|---|---|---|
| Vitest | `npx vitest run --coverage --coverage.reporter=lcov --coverage.reporter=text` | `coverage/lcov.info` |
| Jest | `npx jest --coverage --coverageReporters=lcov --coverageReporters=text` | `coverage/lcov.info` |
| Mocha | `npx c8 --reporter=lcov --reporter=text mocha` (or `nyc`) | `coverage/lcov.info` |
| node:test | `node --test --experimental-test-coverage --test-reporter=lcov --test-reporter-destination=lcov.info --test-reporter=spec --test-reporter-destination=stdout` | `lcov.info` (if it comes out empty, run it without a folder argument, or pass a glob such as `"test/**/*.test.js"`) |
| Playwright/Cypress | E2E coverage requires instrumentation (istanbul); usually out of scope — focus on unit/integration |

Coverage dependencies: Vitest → `@vitest/coverage-v8`; Mocha → `c8`. Use the package manager matching the lockfile (`pnpm-lock.yaml` → pnpm, `yarn.lock` → yarn, `bun.lockb` → bun, otherwise npm).

Lint: `npx eslint .` or `npx biome check .`; types: `npx tsc --noEmit`.

## Python

| Runner | Command | Report |
|---|---|---|
| pytest | `python -m pytest --cov=<package> --cov-branch --cov-report=xml --cov-report=term-missing` | `coverage.xml` (Cobertura) |
| unittest | `python -m coverage run --branch -m unittest discover && python -m coverage xml` | `coverage.xml` |

Dependencies: `pytest-cov` (or `coverage`). Respect the project's environment: `poetry run`, `uv run`, `pipenv run`, `.venv`.
Lint: `ruff check .` (or `flake8`); types: `mypy .` if configured.

## Go

```bash
go test ./... -covermode=atomic -coverprofile=coverage.out
go tool cover -func=coverage.out   # per-function summary
```
Report: `coverage.out` (coverprofile). Lint: `go vet ./...`, `golangci-lint run` if present.

## Java / Kotlin

- **Maven + JaCoCo:** `mvn -q verify jacoco:report` → `target/site/jacoco/jacoco.xml`. If the plugin isn't in `pom.xml`, use `mvn org.jacoco:jacoco-maven-plugin:prepare-agent test org.jacoco:jacoco-maven-plugin:report`.
- **Gradle:** apply the `jacoco` plugin and run `./gradlew test jacocoTestReport` (enable `xml.required = true`) → `build/reports/jacoco/test/jacocoTestReport.xml`. Kotlin can also use Kover: `./gradlew koverXmlReport`.

## C# / .NET

```bash
dotnet test --collect:"XPlat Code Coverage"
```
Report: `TestResults/<guid>/coverage.cobertura.xml` (Cobertura). Requires `coverlet.collector` in the test project (the default template already includes it).

## Rust

```bash
cargo llvm-cov --lcov --output-path lcov.info
```
(install `cargo-llvm-cov`) or `cargo tarpaulin --out Lcov`. Lint: `cargo clippy`.

## Ruby

SimpleCov in `spec_helper`/`test_helper` with `SimpleCov::Formatter::LcovFormatter` (gem `simplecov-lcov`) → `coverage/lcov/*.lcov`. Or `simplecov-cobertura`.

## PHP

```bash
XDEBUG_MODE=coverage vendor/bin/phpunit --coverage-cobertura coverage.xml
```
(or `--coverage-clover`; prefer Cobertura). Requires Xdebug or PCOV.

## Report formats

| Format | Recognized by |
|---|---|
| lcov | `SF:`, `DA:`, `BRDA:`, `FN:` lines |
| Cobertura XML | `<coverage>` root with `<class filename=...>` |
| JaCoCo XML | `<report>` root with `<package>/<sourcefile>` |
| Go coverprofile | first line `mode: set|count|atomic` |

If the project only produces another format (clover, json), configure one of the above — almost every tool supports lcov or Cobertura.
