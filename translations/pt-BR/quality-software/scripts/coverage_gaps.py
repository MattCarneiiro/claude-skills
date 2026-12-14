#!/usr/bin/env python3
"""Lê um relatório de cobertura e ranqueia as lacunas mais arriscadas.

Uso:
  python coverage_gaps.py <relatorio> [--root DIR] [--top N] [--json]
                          [--exclude GLOB ...] [--since-days N] [--compare RELATORIO_ANTIGO]

Formatos (detecção automática): lcov (.info), Cobertura XML, JaCoCo XML, Go coverprofile.

Risco = linhas não cobertas (+ metade dos branches não cobertos) × (1 + ln(1 + commits recentes)).
Código que muda muito e não tem teste sobe no ranking.

Somente biblioteca padrão.
"""
import argparse
import fnmatch
import json
import math
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

DEFAULT_EXCLUDES = [
    "*.test.*", "*.spec.*", "test/*", "tests/*", "*/test/*", "*/tests/*", "*/__tests__/*",
    "test_*.py", "*_test.py", "*_test.go", "*Test.java", "*Test.kt", "*Tests.cs", "*Test.cs",
    "*_spec.rb", "*Test.php", "conftest.py", "*/__mocks__/*", "*/mocks/*", "*/fixtures/*",
    "*.d.ts", "*/generated/*", "*_pb2.py", "*.pb.go", "*/migrations/*",
    "*node_modules*", "*/vendor/*",
]


class FileCov:
    def __init__(self, path):
        self.path = path
        self.lines = {}          # linha -> hits
        self.br_total = 0
        self.br_hit = 0
        self.functions = {}      # nome -> (linha, hits)

    def add_line(self, n, hits):
        self.lines[n] = max(self.lines.get(n, 0), hits)

    @property
    def total(self):
        return len(self.lines)

    @property
    def covered(self):
        return sum(1 for h in self.lines.values() if h > 0)

    @property
    def uncovered_lines(self):
        return sorted(n for n, h in self.lines.items() if h == 0)


def get(files, path):
    path = path.replace("\\", "/")
    if path not in files:
        files[path] = FileCov(path)
    return files[path]


# ---------------------------------------------------------------- parsers
def parse_lcov(text):
    files, cur = {}, None
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("SF:"):
            cur = get(files, line[3:])
        elif cur is None:
            continue
        elif line.startswith("DA:"):
            parts = line[3:].split(",")
            cur.add_line(int(parts[0]), int(float(parts[1])))
        elif line.startswith("BRDA:"):
            parts = line[5:].split(",")
            cur.br_total += 1
            if parts[3] not in ("-", "0"):
                cur.br_hit += 1
        elif line.startswith("FN:"):
            ln, name = line[3:].split(",", 1)
            cur.functions.setdefault(name, (int(ln.split(",")[0]), 0))
        elif line.startswith("FNDA:"):
            hits, name = line[5:].split(",", 1)
            ln = cur.functions.get(name, (0, 0))[0]
            cur.functions[name] = (ln, int(float(hits)))
        elif line == "end_of_record":
            cur = None
    return files


def parse_cobertura(root_el, root_dir):
    files = {}
    sources = [s.text.strip() for s in root_el.iter("source") if s.text and s.text.strip()]
    for cls in root_el.iter("class"):
        fname = cls.get("filename", "")
        path = fname
        for src in sources:
            cand = os.path.join(src, fname)
            if os.path.exists(cand) or (root_dir and os.path.exists(os.path.join(root_dir, cand))):
                path = cand
                break
        fc = get(files, path)
        lines_el = cls.find("lines")
        for ln in (lines_el.iter("line") if lines_el is not None else []):
            fc.add_line(int(ln.get("number")), int(float(ln.get("hits", "0"))))
            if ln.get("branch") == "true":
                m = re.search(r"\((\d+)/(\d+)\)", ln.get("condition-coverage", ""))
                if m:
                    fc.br_hit += int(m.group(1))
                    fc.br_total += int(m.group(2))
        methods = cls.find("methods")
        for meth in (methods.iter("method") if methods is not None else []):
            mlines = [(int(l.get("number")), int(float(l.get("hits", "0")))) for l in meth.iter("line")]
            if mlines:
                first = min(mlines)
                fc.functions[meth.get("name")] = (first[0], max(h for _, h in mlines))
    return files


def parse_jacoco(root_el):
    files = {}
    for pkg in root_el.iter("package"):
        pname = pkg.get("name", "")
        method_by_file = {}
        for cls in pkg.findall("class"):
            src = cls.get("sourcefilename")
            for m in cls.findall("method"):
                covered = 0
                for c in m.findall("counter"):
                    if c.get("type") == "LINE":
                        covered = int(c.get("covered", "0"))
                method_by_file.setdefault(src, {})[m.get("name")] = (int(m.get("line", "0")), covered)
        for sf in pkg.findall("sourcefile"):
            fc = get(files, f"{pname}/{sf.get('name')}" if pname else sf.get("name"))
            for ln in sf.findall("line"):
                ci, mb, cb = int(ln.get("ci", "0")), int(ln.get("mb", "0")), int(ln.get("cb", "0"))
                fc.add_line(int(ln.get("nr")), ci)
                fc.br_total += mb + cb
                fc.br_hit += cb
            for name, v in method_by_file.get(sf.get("name"), {}).items():
                if name not in ("<init>", "<clinit>"):
                    fc.functions[name] = v
    return files


def parse_go(text, root_dir):
    module = None
    if root_dir:
        gomod = os.path.join(root_dir, "go.mod")
        if os.path.exists(gomod):
            m = re.search(r"^module\s+(\S+)", open(gomod, encoding="utf-8").read(), re.M)
            module = m.group(1) if m else None
    files = {}
    rx = re.compile(r"^(.+):(\d+)\.\d+,(\d+)\.\d+ \d+ (\d+)$")
    for line in text.splitlines()[1:]:
        m = rx.match(line.strip())
        if not m:
            continue
        path = m.group(1)
        if module and path.startswith(module + "/"):
            path = path[len(module) + 1:]
        fc = get(files, path)
        for n in range(int(m.group(2)), int(m.group(3)) + 1):
            fc.add_line(n, int(m.group(4)))
    return files


def load(report, root_dir):
    text = open(report, encoding="utf-8", errors="replace").read()
    head = text.lstrip()[:2000]
    if head.startswith("mode:"):
        return "go", parse_go(text, root_dir)
    if head.startswith("<"):
        el = ET.fromstring(text)
        if el.tag == "report":
            return "jacoco", parse_jacoco(el)
        if el.tag == "coverage":
            return "cobertura", parse_cobertura(el, root_dir)
        sys.exit(f"XML não reconhecido (raiz <{el.tag}>). Use Cobertura ou JaCoCo.")
    if "SF:" in text:
        return "lcov", parse_lcov(text)
    sys.exit("Formato de relatório não reconhecido. Veja references/coverage-tools.md.")


# ---------------------------------------------------------------- git churn
def churn(root_dir, since_days):
    try:
        out = subprocess.run(
            ["git", "-C", root_dir, "log", f"--since={since_days} days ago", "--name-only", "--format="],
            capture_output=True, text=True, timeout=60)
        top = subprocess.run(["git", "-C", root_dir, "rev-parse", "--show-toplevel"],
                             capture_output=True, text=True, timeout=10).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return {}, None
    if out.returncode != 0:
        return {}, None
    counts = {}
    for f in out.stdout.splitlines():
        if f.strip():
            counts[f.strip()] = counts.get(f.strip(), 0) + 1
    return counts, top


def churn_for(path, root_dir, counts, git_top):
    if not counts:
        return 0
    p = path
    if os.path.isabs(p) and git_top:
        p = os.path.relpath(p, git_top)
    elif git_top and root_dir:
        p = os.path.relpath(os.path.join(root_dir, p), git_top)
    p = p.replace("\\", "/")
    if p in counts:
        return counts[p]
    # sufixo (relatórios com caminhos relativos a outra base)
    best = [c for k, c in counts.items() if k.endswith("/" + path.lstrip("./")) or path.endswith("/" + k)]
    return max(best) if best else 0


# ---------------------------------------------------------------- saída
def ranges(nums, limit=12):
    out, start, prev = [], None, None
    for n in nums:
        if start is None:
            start = prev = n
        elif n == prev + 1:
            prev = n
        else:
            out.append(f"{start}-{prev}" if start != prev else str(start))
            start = prev = n
    if start is not None:
        out.append(f"{start}-{prev}" if start != prev else str(start))
    return ", ".join(out[:limit]) + (f" … (+{len(out) - limit})" if len(out) > limit else "")


def pct(a, b):
    return round(100.0 * a / b, 1) if b else None


def display_path(path, root_dir):
    if root_dir and os.path.isabs(path):
        try:
            return os.path.relpath(path, root_dir).replace("\\", "/")
        except ValueError:
            pass
    return path


def summarize(files):
    t = sum(f.total for f in files.values())
    c = sum(f.covered for f in files.values())
    bt = sum(f.br_total for f in files.values())
    bh = sum(f.br_hit for f in files.values())
    return {"files": len(files), "lines_total": t, "lines_covered": c, "line_pct": pct(c, t),
            "branches_total": bt, "branches_covered": bh, "branch_pct": pct(bh, bt)}


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("report")
    ap.add_argument("--root", default=".", help="raiz do projeto (para git e caminhos)")
    ap.add_argument("--top", type=int, default=20)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--exclude", action="append", default=[], help="glob a ignorar (repetível)")
    ap.add_argument("--no-default-excludes", action="store_true")
    ap.add_argument("--since-days", type=int, default=180)
    ap.add_argument("--compare", help="relatório anterior para mostrar antes × depois")
    a = ap.parse_args()

    root_dir = os.path.abspath(a.root)
    fmt, files = load(a.report, root_dir)
    pats = a.exclude + ([] if a.no_default_excludes else DEFAULT_EXCLUDES)

    def excluded(p):
        q = display_path(p, root_dir).replace("\\", "/").lower()
        return any(fnmatch.fnmatch(q, pat.lower()) or fnmatch.fnmatch(os.path.basename(q), pat.lower())
                   for pat in pats)

    files = {p: f for p, f in files.items() if not excluded(p)}
    counts, git_top = churn(root_dir, a.since_days)

    rows = []
    for p, f in files.items():
        unc = f.uncovered_lines
        br_miss = f.br_total - f.br_hit
        if not unc and not br_miss:
            continue
        ch = churn_for(p, root_dir, counts, git_top)
        score = (len(unc) + 0.5 * br_miss) * (1 + math.log(1 + ch))
        rows.append({
            "file": display_path(p, root_dir),
            "line_pct": pct(f.covered, f.total),
            "branch_pct": pct(f.br_hit, f.br_total),
            "uncovered_lines": len(unc),
            "missed_branches": br_miss,
            "churn": ch,
            "risk": round(score, 1),
            "uncovered_ranges": ranges(unc),
            "uncovered_functions": sorted(n for n, (_, h) in f.functions.items() if h == 0),
        })
    rows.sort(key=lambda r: -r["risk"])

    result = {"format": fmt, "summary": summarize(files), "git_churn_available": bool(counts),
              "gaps": rows[: a.top], "fully_covered_files": sum(1 for f in files.values()
                                                                if not f.uncovered_lines and f.br_hit == f.br_total)}
    if a.compare:
        _, old = load(a.compare, root_dir)
        old = {p: f for p, f in old.items() if not excluded(p)}
        result["before"] = summarize(old)

    if a.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return

    s = result["summary"]
    print(f"# Lacunas de cobertura ({fmt})\n")
    if a.compare:
        b = result["before"]
        print(f"- Linhas: {b['line_pct']}% → {s['line_pct']}%  ({b['lines_covered']}/{b['lines_total']} → {s['lines_covered']}/{s['lines_total']})")
        if s["branches_total"]:
            print(f"- Branches: {b['branch_pct']}% → {s['branch_pct']}%")
    else:
        print(f"- Linhas: {s['line_pct']}% ({s['lines_covered']}/{s['lines_total']})")
        if s["branches_total"]:
            print(f"- Branches: {s['branch_pct']}% ({s['branches_covered']}/{s['branches_total']})")
    print(f"- Arquivos analisados: {s['files']} (100% cobertos: {result['fully_covered_files']})")
    if not counts:
        print("- Histórico git indisponível: ranking só por linhas não cobertas.")
    print()
    if not rows:
        print("Nenhuma lacuna encontrada.")
        return
    print("| # | Arquivo | Linhas % | Branches % | Não cobertas | Branches perdidos | Commits | Risco |")
    print("|---|---|---|---|---|---|---|---|")
    for i, r in enumerate(result["gaps"], 1):
        bp = "-" if r["branch_pct"] is None else r["branch_pct"]
        print(f"| {i} | {r['file']} | {r['line_pct']} | {bp} | {r['uncovered_lines']} | {r['missed_branches']} | {r['churn']} | {r['risk']} |")
    print()
    for i, r in enumerate(result["gaps"], 1):
        print(f"{i}. {r['file']} — linhas sem cobertura: {r['uncovered_ranges'] or '-'}")
        if r["uncovered_functions"]:
            print(f"   funções nunca executadas: {', '.join(r['uncovered_functions'][:15])}")


if __name__ == "__main__":
    main()
