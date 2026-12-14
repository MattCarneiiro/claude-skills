---
name: quality-software
description: Assesses and improves software quality with a primary focus on test coverage — auto-detects the stack, runs lint and tests with coverage, finds the riskiest gaps, WRITES the missing tests (in parallel for large projects), verifies they pass, and delivers a before/after report with a code review and a minimal security check. Use this whenever the user mentions code quality, test coverage, coverage reports, "add more tests", "what isn't tested", missing tests, getting a project/PR production-ready, a quality audit, or making a project "more reliable" — even if they don't say "coverage" explicitly. Works with any language (JS/TS, Python, Go, Java/Kotlin, C#, Rust, Ruby, PHP...).
---

# Quality Software

The goal is to make the project **measurably** more reliable: measure coverage, close the gaps that matter with good tests, prove it improved, and report the rest.

Line coverage is only an indicator. A test that executes a line without checking anything inflates the number and protects no one. That is why this skill works in terms of **behaviors** (the coverage checklist) and uses the number only as a guide and as proof.

## Workflow

Follow the steps in order. Each one feeds the next.

### 1. Scope

Find out what to assess:
- **The whole project** (default, when the user says nothing).
- **Only the diff / current branch** — if the user mentions a PR, a branch, "my changes". In that case prioritize files from `git diff --name-only <base>...HEAD`.
- **A module/folder** the user names.

### 2. Detect the stack

```bash
python <skill-dir>/scripts/detect_stack.py <project-root>
```

It returns JSON with, for each project found (monorepos have several): language, package manager, test framework, coverage tool, linter, and **suggested commands** for lint, test and coverage. The commands are a starting point: check the project's own scripts (`package.json` scripts, `Makefile`, `tox.ini`, CI in `.github/workflows`) — if the project already has its own test command, use it, because that is what the team runs.

If nothing is detected, read `references/coverage-tools.md` and investigate manually.

### 3. Baseline (before changing anything)

1. Run the **linter** and keep the result (don't auto-fix everything — report it; fix only what is trivial and safe, such as formatting, if the project already has a formatter configured).
2. Run the **tests with coverage**, producing a machine-readable report (lcov, Cobertura XML, JaCoCo XML or Go coverprofile). Commands per stack are in `references/coverage-tools.md`.
3. Record: total tests, failures, line coverage and branch coverage.

If the coverage tool isn't installed, add it as a **dev dependency** (e.g. `pytest-cov`, `@vitest/coverage-v8`) and note it in the report — it is a change to the project and the user needs to know.

If **tests already fail before** you touch anything, don't hide it: record which ones fail and why (a summary), and still measure coverage when possible. Don't "fix" existing tests by changing what they check.

### 4. Find the gaps

```bash
python <skill-dir>/scripts/coverage_gaps.py <report> --root <project-root> --top 20
```

Accepted formats: lcov (`.info`), Cobertura XML, JaCoCo XML, Go coverprofile — detected automatically. The script ranks files by **risk**: uncovered lines × how often the file changes in git (code that changes a lot and has no tests is where bugs are born). Use `--json` for structured output and `--exclude` to skip generated code.

Then **read the code** of the top targets. The ranking tells you where to look; the checklist tells you what to test. Drop from the list what isn't worth testing (generated code, trivial glue, a `main` that only wires dependencies) and say why in the report.

### 5. Plan with the coverage checklist

Read `references/coverage-checklist.md`. For each target unit (function/class/endpoint), go through the checklist and list the **behaviors** that need a test: happy path, edge cases, errors, branches, state, integrations. That becomes the test plan — writing from the checklist, rather than from the red lines, is what prevents tests that merely "run over" the code.

### 6. Write the tests

Before writing, look at 2–3 existing tests in the project and **copy its conventions**: where files live, naming, assertion style, fixtures/factories, how mocks are done. Tests that look like the team's own get maintained; tests that look foreign get deleted.

**Parallel work.** If there are 3 or more independent targets (different modules that don't share a test file), split the work across subagents (the Agent tool), one per module or group of modules, all launched in the same message. Each subagent receives:
- the path of the target code and the behavior plan for that target;
- the project's test conventions (an example of an existing test);
- the path to `references/coverage-checklist.md`;
- the command to run **only its own tests**;
- the rule: it only creates/edits its own test files, does not change production code, and returns the list of tests created plus any suspected bug.

Two subagents never write to the same file. If no subagent tool is available, do one target at a time.

**Rules for the tests:**
- Each test checks one behavior with assertions about the result — not just "didn't throw".
- Deterministic: no dependence on the current time, network, execution order or unseeded randomness. Mock clock/network/IO at the boundary.
- **Don't change production code to make a test pass.** If a test reveals a real bug, keep the test documenting the correct behavior, mark it as an expected failure in the framework's idiomatic way (`xfail`, `it.fails`/`test.failing`, `t.Skip` with a reason, `@Disabled("bug: ...")`) and list the bug in the report. Fixing it is the user's decision.

### 7. Verify

1. Run the **full suite** with coverage again. Every new test must pass (except those marked as bugs).
2. Run the new tests **twice** — if the result changes, they are flaky: fix or remove them.
3. Compare before × after with `coverage_gaps.py --compare <old-report>` on the new report.
4. **Optional, for critical modules** (business rules, money calculations, authentication): run mutation testing to check that the tests actually detect changes in the code. See `references/mutation-testing.md`. Offer it to the user on large projects — it is slow.

### 8. Review and minimal security

- **Quick review** of the riskiest files: high complexity, obvious duplication, swallowed errors, dead code. List them, don't rewrite.
- **Minimal security** — follow `references/security-minimal.md` (secrets in code, known vulnerable dependencies, a few dangerous patterns). It is a triage, not an audit.

### 9. Report

Deliver it in the chat (and save it as `QUALITY_REPORT.md` at the project root if the user wants a file) using this template:

```markdown
# Quality Report — <project>

## Summary
- Line coverage: X% → Y% (+Z pp)
- Branch coverage: X% → Y% (when available)
- Tests: N before → M after (K new), all passing | F pre-existing failures
- Bugs found by the new tests: B

## Tests added
| Test file | Target | Behaviors covered |
|---|---|---|

## Suspected bugs
(test that documents it, expected × observed behavior)

## Remaining gaps
(what wasn't covered and why: not worth it, needs infrastructure, user's decision)

## Lint and review
(issues by severity: high / medium / low)

## Security (minimal triage)
(findings, or "nothing found in the basic checks")

## Project changes besides tests
(dev dependencies added, configs created)

## Suggested next steps
```

Be honest with the numbers: if coverage rose only a little because what's left is code not worth testing, say so — an inflated number built on empty tests is worse than a low, real one.

## References

| File | When to read |
|---|---|
| `references/coverage-tools.md` | Step 3 — test/coverage commands per stack and report formats |
| `references/coverage-checklist.md` | Steps 5 and 6 — what to test in each unit and how to tell a test is good |
| `references/mutation-testing.md` | Step 7, optional — mutation tools per stack |
| `references/security-minimal.md` | Step 8 — basic security triage |
