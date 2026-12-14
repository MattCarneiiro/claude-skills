# Triagem mínima de segurança

Isto é uma triagem rápida, não uma auditoria. Reporte o que achar; não reescreva código sem pedir. Para análise profunda, recomende uma revisão de segurança dedicada.

## 1. Segredos no código

Procure (ignorando `node_modules`, `vendor`, `.venv`, `dist`, `build`, lockfiles):
- Chaves com formato conhecido: `AKIA[0-9A-Z]{16}` (AWS), `ghp_`/`github_pat_` (GitHub), `sk-` / `sk_live_` (OpenAI/Stripe), `xox[baprs]-` (Slack), `-----BEGIN (RSA |EC )?PRIVATE KEY-----`.
- Atribuições suspeitas: `(password|passwd|secret|api_key|apikey|token)\s*[:=]\s*["'][^"']{8,}["']`.
- Arquivos `.env` com valores reais versionados (`git ls-files | grep -E '(^|/)\.env'`).

Valores de exemplo óbvios (`changeme`, `xxx`, fixtures de teste) não contam. **Nunca repita o valor do segredo no relatório** — informe arquivo e linha.

## 2. Dependências vulneráveis

Rode o auditor nativo, se disponível, e liste só vulnerabilidades altas/críticas:

| Stack | Comando |
|---|---|
| npm/pnpm/yarn | `npm audit --omit=dev` / `pnpm audit --prod` / `yarn npm audit` |
| Python | `pip-audit` (se instalado) |
| Go | `govulncheck ./...` (se instalado) |
| Rust | `cargo audit` (se instalado) |
| .NET | `dotnet list package --vulnerable` |
| Ruby | `bundle audit` (se instalado) |
| PHP | `composer audit` |

Se a ferramenta não existe, diga isso no relatório em vez de instalar.

## 3. Padrões perigosos (grep rápido)

- SQL montado com concatenação/interpolação de entrada (`"SELECT ... " + `, f-strings com `SELECT`).
- Execução dinâmica: `eval(`, `exec(`, `new Function(`, `child_process.exec(` / `subprocess` com `shell=True` usando entrada externa.
- Desserialização insegura: `pickle.loads`, `yaml.load(` sem `SafeLoader`, `BinaryFormatter`.
- HTML sem escape: `dangerouslySetInnerHTML`, `innerHTML =`, `v-html`, `|safe`.
- TLS desligado: `verify=False`, `rejectUnauthorized: false`, `InsecureSkipVerify: true`.
- CORS aberto com credenciais (`Access-Control-Allow-Origin: *` + credentials).

Para cada achado: arquivo:linha, por que é risco, gravidade estimada. Achado só é relevante se a entrada vier de fora (usuário, rede) — diga quando não deu para confirmar.
