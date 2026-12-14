#!/usr/bin/env python3
"""Detecta a stack de um projeto e sugere comandos de lint, teste e cobertura.

Uso: python detect_stack.py [raiz] [--max-depth N]

Imprime JSON: {"root": ..., "projects": [ {path, language, package_manager,
test_framework, coverage_tool, linters, commands: {lint, test, coverage},
coverage_report, notes} ]}

Somente biblioteca padrão. Não executa nada do projeto; só lê arquivos.
"""
import argparse
import json
import os
import re
import sys

SKIP_DIRS = {
    "node_modules", ".git", ".venv", "venv", "env", "__pycache__", "dist", "build",
    "target", "vendor", ".next", ".nuxt", "coverage", ".tox", ".mypy_cache",
    ".pytest_cache", "bin", "obj", ".gradle", ".idea", ".vscode",
}

MANIFESTS = {
    "package.json": "js",
    "pyproject.toml": "python",
    "setup.py": "python",
    "setup.cfg": "python",
    "requirements.txt": "python",
    "Pipfile": "python",
    "go.mod": "go",
    "pom.xml": "java",
    "build.gradle": "java",
    "build.gradle.kts": "java",
    "Cargo.toml": "rust",
    "Gemfile": "ruby",
    "composer.json": "php",
}


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def exists(d, *names):
    return any(os.path.exists(os.path.join(d, n)) for n in names)


def find_project_dirs(root, max_depth):
    """Retorna {dir: set(linguagens)} para cada pasta com manifesto."""
    found = {}
    root_depth = root.rstrip(os.sep).count(os.sep)
    for dirpath, dirnames, filenames in os.walk(root):
        depth = dirpath.rstrip(os.sep).count(os.sep) - root_depth
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
        if depth >= max_depth:
            dirnames[:] = []
        langs = {MANIFESTS[f] for f in filenames if f in MANIFESTS}
        if any(f.endswith((".csproj", ".fsproj", ".sln")) for f in filenames):
            langs.add("dotnet")
        if langs:
            found[dirpath] = langs
    return found


# ---------------------------------------------------------------- JS / TS
def detect_js(d):
    pkg = {}
    try:
        pkg = json.loads(read(os.path.join(d, "package.json")) or "{}")
    except json.JSONDecodeError:
        pass
    deps = {}
    for k in ("dependencies", "devDependencies", "peerDependencies"):
        deps.update(pkg.get(k) or {})
    scripts = pkg.get("scripts") or {}

    if exists(d, "pnpm-lock.yaml"):
        pm, run, x = "pnpm", "pnpm run", "pnpm exec"
    elif exists(d, "yarn.lock"):
        pm, run, x = "yarn", "yarn", "yarn"
    elif exists(d, "bun.lockb", "bun.lock"):
        pm, run, x = "bun", "bun run", "bunx"
    else:
        pm, run, x = "npm", "npm run", "npx"

    lang = "typescript" if ("typescript" in deps or exists(d, "tsconfig.json")) else "javascript"
    test_script = scripts.get("test", "")
    notes = []

    if "vitest" in deps or "vitest" in test_script:
        fw = "vitest"
        cov_tool = "@vitest/coverage-v8" if "@vitest/coverage-v8" in deps else (
            "@vitest/coverage-istanbul" if "@vitest/coverage-istanbul" in deps else None)
        test = f"{x} vitest run"
        cov = f"{x} vitest run --coverage --coverage.reporter=lcov --coverage.reporter=text"
        report = "coverage/lcov.info"
        if not cov_tool:
            notes.append("Instalar @vitest/coverage-v8 como devDependency para cobertura.")
            cov_tool = "@vitest/coverage-v8 (ausente)"
    elif "jest" in deps or "jest" in test_script:
        fw = "jest"
        cov_tool = "jest (istanbul embutido)"
        test = f"{x} jest"
        cov = f"{x} jest --coverage --coverageReporters=lcov --coverageReporters=text"
        report = "coverage/lcov.info"
    elif "mocha" in deps or "mocha" in test_script:
        fw = "mocha"
        cov_tool = "c8" if "c8" in deps else ("nyc" if "nyc" in deps else None)
        tool = "nyc" if cov_tool == "nyc" else "c8"
        test = f"{x} mocha"
        cov = f"{x} {tool} --reporter=lcov --reporter=text mocha"
        report = "coverage/lcov.info"
        if not cov_tool:
            notes.append("Instalar c8 como devDependency para cobertura.")
            cov_tool = "c8 (ausente)"
    elif "node --test" in test_script or "node:test" in test_script:
        fw = "node:test"
        cov_tool = "node (embutido)"
        test = "node --test"
        cov = ("node --test --experimental-test-coverage --test-reporter=lcov "
               "--test-reporter-destination=lcov.info --test-reporter=spec "
               "--test-reporter-destination=stdout")
        report = "lcov.info"
    else:
        fw, cov_tool, test, cov, report = None, None, None, None, None
        notes.append("Nenhum framework de teste detectado. Sugestão: vitest (TS/ESM) ou node:test (sem dependências).")

    if test_script and "no test specified" not in test_script:
        test = f"{run} test"
        notes.append(f"O projeto tem script de teste próprio: \"{test_script}\" — prefira-o.")
    if scripts.get("coverage"):
        notes.append(f"Script de cobertura do projeto: \"{scripts['coverage']}\".")

    linters = []
    lint_cmd = None
    if "@biomejs/biome" in deps:
        linters.append("biome")
        lint_cmd = f"{x} biome check ."
    if "eslint" in deps:
        linters.append("eslint")
        lint_cmd = f"{x} eslint ."
    if scripts.get("lint"):
        lint_cmd = f"{run} lint"
    if lang == "typescript":
        linters.append("tsc")
        lint_cmd = (lint_cmd + f" && {x} tsc --noEmit") if lint_cmd else f"{x} tsc --noEmit"

    e2e = [t for t in ("@playwright/test", "cypress") if t in deps]
    if e2e:
        notes.append(f"Testes E2E presentes ({', '.join(e2e)}); cobertura acima é de unit/integração.")

    return dict(language=lang, package_manager=pm, test_framework=fw, coverage_tool=cov_tool,
                linters=linters, commands=dict(lint=lint_cmd, test=test, coverage=cov),
                coverage_report=report, notes=notes)


# ---------------------------------------------------------------- Python
def detect_python(d):
    text = " ".join(read(os.path.join(d, f)) for f in (
        "pyproject.toml", "setup.cfg", "setup.py", "requirements.txt",
        "requirements-dev.txt", "requirements_dev.txt", "dev-requirements.txt", "Pipfile", "tox.ini"))
    low = text.lower()
    notes = []

    if exists(d, "uv.lock"):
        pm, pre = "uv", "uv run "
    elif exists(d, "poetry.lock") or "[tool.poetry" in low:
        pm, pre = "poetry", "poetry run "
    elif exists(d, "Pipfile"):
        pm, pre = "pipenv", "pipenv run "
    else:
        pm, pre = "pip", ""

    has_pytest = "pytest" in low or exists(d, "pytest.ini", "conftest.py")
    pkg = guess_python_package(d)
    cov_target = f"--cov={pkg}" if pkg else "--cov=."
    if has_pytest:
        fw = "pytest"
        cov_tool = "pytest-cov" if "pytest-cov" in low else "pytest-cov (ausente)"
        if "pytest-cov" not in low:
            notes.append("Instalar pytest-cov como dependência de desenvolvimento.")
        test = f"{pre}python -m pytest"
        cov = f"{pre}python -m pytest {cov_target} --cov-branch --cov-report=xml --cov-report=term-missing"
    else:
        fw = "unittest"
        cov_tool = "coverage" if "coverage" in low else "coverage (ausente)"
        test = f"{pre}python -m unittest discover"
        cov = f"{pre}python -m coverage run --branch -m unittest discover && {pre}python -m coverage xml"
        notes.append("pytest não detectado; usando unittest. pytest pode rodar testes unittest também.")

    linters, lint = [], None
    if "ruff" in low:
        linters.append("ruff")
        lint = f"{pre}ruff check ."
    elif "flake8" in low:
        linters.append("flake8")
        lint = f"{pre}flake8"
    elif "pylint" in low:
        linters.append("pylint")
        lint = f"{pre}pylint {pkg or '.'}"
    if "mypy" in low:
        linters.append("mypy")
        lint = (lint + " && " if lint else "") + f"{pre}mypy ."

    return dict(language="python", package_manager=pm, test_framework=fw, coverage_tool=cov_tool,
                linters=linters, commands=dict(lint=lint, test=test, coverage=cov),
                coverage_report="coverage.xml", notes=notes)


def guess_python_package(d):
    for base in ("src", "."):
        b = os.path.join(d, base)
        if not os.path.isdir(b):
            continue
        for name in sorted(os.listdir(b)):
            p = os.path.join(b, name)
            if (os.path.isdir(p) and name not in SKIP_DIRS and not name.startswith((".", "test"))
                    and os.path.exists(os.path.join(p, "__init__.py"))):
                return name
    return None


# ---------------------------------------------------------------- outros
def detect_go(d):
    has_lint = exists(d, ".golangci.yml", ".golangci.yaml", ".golangci.toml")
    return dict(language="go", package_manager="go modules", test_framework="go test",
                coverage_tool="go cover (embutido)",
                linters=["go vet"] + (["golangci-lint"] if has_lint else []),
                commands=dict(lint="go vet ./..." + (" && golangci-lint run" if has_lint else ""),
                              test="go test ./...",
                              coverage="go test ./... -covermode=atomic -coverprofile=coverage.out"),
                coverage_report="coverage.out", notes=[])


def detect_java(d):
    notes = []
    if exists(d, "pom.xml"):
        pom = read(os.path.join(d, "pom.xml"))
        has_jacoco = "jacoco" in pom
        mvn = "./mvnw" if exists(d, "mvnw") else "mvn"
        cov = (f"{mvn} -q verify jacoco:report" if has_jacoco else
               f"{mvn} org.jacoco:jacoco-maven-plugin:prepare-agent test org.jacoco:jacoco-maven-plugin:report")
        if not has_jacoco:
            notes.append("JaCoCo não está no pom.xml; o comando usa o plugin sem alterar o pom.")
        return dict(language="java/kotlin", package_manager="maven",
                    test_framework="junit" if "junit" in pom.lower() else "desconhecido",
                    coverage_tool="jacoco", linters=[],
                    commands=dict(lint=None, test=f"{mvn} test", coverage=cov),
                    coverage_report="target/site/jacoco/jacoco.xml", notes=notes)
    gradle = read(os.path.join(d, "build.gradle")) + read(os.path.join(d, "build.gradle.kts"))
    gw = "./gradlew" if exists(d, "gradlew") else "gradle"
    kover = "kover" in gradle
    if "jacoco" not in gradle and not kover:
        notes.append("Adicionar o plugin 'jacoco' (com xml.required = true) ao build para cobertura.")
    return dict(language="java/kotlin", package_manager="gradle", test_framework="junit",
                coverage_tool="kover" if kover else "jacoco", linters=[],
                commands=dict(lint=None, test=f"{gw} test",
                              coverage=f"{gw} koverXmlReport" if kover else f"{gw} test jacocoTestReport"),
                coverage_report=("build/reports/kover/report.xml" if kover else
                                 "build/reports/jacoco/test/jacocoTestReport.xml"), notes=notes)


def detect_dotnet(d):
    return dict(language="csharp/dotnet", package_manager="dotnet/nuget", test_framework="dotnet test",
                coverage_tool="coverlet.collector", linters=["dotnet format"],
                commands=dict(lint="dotnet format --verify-no-changes", test="dotnet test",
                              coverage='dotnet test --collect:"XPlat Code Coverage"'),
                coverage_report="**/TestResults/*/coverage.cobertura.xml",
                notes=["O projeto de testes precisa do pacote coverlet.collector."])


def detect_rust(d):
    return dict(language="rust", package_manager="cargo", test_framework="cargo test",
                coverage_tool="cargo-llvm-cov", linters=["clippy"],
                commands=dict(lint="cargo clippy -- -D warnings", test="cargo test",
                              coverage="cargo llvm-cov --lcov --output-path lcov.info"),
                coverage_report="lcov.info", notes=["Requer cargo-llvm-cov instalado (ou use cargo tarpaulin --out Lcov)."])


def detect_ruby(d):
    gem = read(os.path.join(d, "Gemfile")).lower()
    rspec = "rspec" in gem or exists(d, "spec")
    return dict(language="ruby", package_manager="bundler", test_framework="rspec" if rspec else "minitest",
                coverage_tool="simplecov" + ("" if "simplecov" in gem else " (ausente)"),
                linters=["rubocop"] if "rubocop" in gem else [],
                commands=dict(lint="bundle exec rubocop" if "rubocop" in gem else None,
                              test="bundle exec rspec" if rspec else "bundle exec rake test",
                              coverage=("bundle exec rspec" if rspec else "bundle exec rake test") +
                              "  # com SimpleCov + simplecov-lcov configurado no helper"),
                coverage_report="coverage/lcov/*.lcov", notes=[])


def detect_php(d):
    comp = read(os.path.join(d, "composer.json")).lower()
    return dict(language="php", package_manager="composer",
                test_framework="pest" if "pestphp" in comp else "phpunit",
                coverage_tool="xdebug/pcov", linters=["phpstan"] if "phpstan" in comp else [],
                commands=dict(lint="vendor/bin/phpstan analyse" if "phpstan" in comp else None,
                              test="vendor/bin/phpunit",
                              coverage="XDEBUG_MODE=coverage vendor/bin/phpunit --coverage-cobertura coverage.xml"),
                coverage_report="coverage.xml", notes=["Requer Xdebug ou PCOV."])


DETECTORS = {"js": detect_js, "python": detect_python, "go": detect_go, "java": detect_java,
             "dotnet": detect_dotnet, "rust": detect_rust, "ruby": detect_ruby, "php": detect_php}


def count_tests(d):
    pat = re.compile(r"(^test_.*\.py$|_test\.py$|\.(test|spec)\.[cm]?[jt]sx?$|_test\.go$|Test\.java$|Tests?\.cs$|_spec\.rb$|Test\.php$)")
    n = 0
    for dirpath, dirnames, filenames in os.walk(d):
        dirnames[:] = [x for x in dirnames if x not in SKIP_DIRS and not x.startswith(".")]
        n += sum(1 for f in filenames if pat.search(f))
    return n


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("root", nargs="?", default=".")
    ap.add_argument("--max-depth", type=int, default=3)
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    if not os.path.isdir(root):
        sys.exit(f"Pasta não encontrada: {root}")

    projects = []
    for d, langs in sorted(find_project_dirs(root, a.max_depth).items()):
        for lang in sorted(langs):
            info = DETECTORS[lang](d)
            info["path"] = os.path.relpath(d, root).replace("\\", "/")
            info["test_files"] = count_tests(d)
            projects.append(info)

    # Em monorepos JS, o package.json raiz costuma só orquestrar; mantenha, mas sinalize.
    ci = [p for p in (".github/workflows", ".gitlab-ci.yml", "azure-pipelines.yml", "Jenkinsfile")
          if os.path.exists(os.path.join(root, p))]
    out = {"root": root, "ci": ci, "projects": projects}
    if not projects:
        out["notes"] = ["Nenhum manifesto reconhecido. Investigue manualmente (ver references/coverage-tools.md)."]
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
