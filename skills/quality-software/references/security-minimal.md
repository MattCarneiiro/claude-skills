# Minimal security triage

This is a quick triage, not an audit. Report what you find; don't rewrite code without asking. For in-depth analysis, recommend a dedicated security review.

## 1. Secrets in code

Search (ignoring `node_modules`, `vendor`, `.venv`, `dist`, `build`, lockfiles) for:
- Keys with a known format: `AKIA[0-9A-Z]{16}` (AWS), `ghp_`/`github_pat_` (GitHub), `sk-` / `sk_live_` (OpenAI/Stripe), `xox[baprs]-` (Slack), `-----BEGIN (RSA |EC )?PRIVATE KEY-----`.
- Suspicious assignments: `(password|passwd|secret|api_key|apikey|token)\s*[:=]\s*["'][^"']{8,}["']`.
- `.env` files with real values under version control (`git ls-files | grep -E '(^|/)\.env'`).

Obvious placeholder values (`changeme`, `xxx`, test fixtures) don't count. **Never repeat the secret's value in the report** — give the file and line.

## 2. Vulnerable dependencies

Run the native auditor, if available, and list only high/critical vulnerabilities:

| Stack | Command |
|---|---|
| npm/pnpm/yarn | `npm audit --omit=dev` / `pnpm audit --prod` / `yarn npm audit` |
| Python | `pip-audit` (if installed) |
| Go | `govulncheck ./...` (if installed) |
| Rust | `cargo audit` (if installed) |
| .NET | `dotnet list package --vulnerable` |
| Ruby | `bundle audit` (if installed) |
| PHP | `composer audit` |

If the tool isn't available, say so in the report instead of installing it.

## 3. Dangerous patterns (quick grep)

- SQL built by concatenating/interpolating input (`"SELECT ... " + `, f-strings containing `SELECT`).
- Dynamic execution: `eval(`, `exec(`, `new Function(`, `child_process.exec(` / `subprocess` with `shell=True` on external input.
- Unsafe deserialization: `pickle.loads`, `yaml.load(` without `SafeLoader`, `BinaryFormatter`.
- Unescaped HTML: `dangerouslySetInnerHTML`, `innerHTML =`, `v-html`, `|safe`.
- TLS disabled: `verify=False`, `rejectUnauthorized: false`, `InsecureSkipVerify: true`.
- Open CORS with credentials (`Access-Control-Allow-Origin: *` + credentials).

For each finding: file:line, why it's a risk, estimated severity. A finding only matters if the input comes from outside (user, network) — say so when you couldn't confirm that.
