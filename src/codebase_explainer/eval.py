"""
Grounding eval for the Codebase Explainer.

The crew can produce a plausible-looking report that is quietly wrong — it has
invented "litellm: a natural-language-processing library", cited files that do
not exist, and emitted run commands that would not run. This script turns those
failure modes into a *number* so prompt/tool changes become provable instead of
vibes (Playbook §3: eval harness before tuning).

It is DETERMINISTIC — it parses a generated report and checks every concrete
claim against the real filesystem of the target. No LLM calls, runs in seconds.

What it checks
  1. file_grounding  — every file named in the file-map actually exists.
  2. dep_grounding   — every library named in the tech stack is a real dependency.
  3. run_command     — the "how to run" command references a real entry point.
  4. concrete_symbols (advisory) — the report cites real functions/classes,
                       not just generic prose.

What it does NOT catch: semantic hallucination in prose descriptions
(e.g. a *correct* library name with a *wrong* one-line description). That needs
an LLM judge — a worthwhile next layer, deliberately not built here.

Usage
  python -m codebase_explainer.eval                       # uses outputs/generated_report.md,
                                                           # target read from the report header
  python -m codebase_explainer.eval <report.md> <target>  # explicit
Exit code is non-zero if any non-advisory check fails (CI-friendly).
"""
import re
import sys
import pathlib

from codebase_explainer.tools.file_tools import SKIP_DIRS

# Dependency-manifest files we treat as the source of truth for "real library".
_DEP_FILES = [
    "pyproject.toml", "requirements.txt", "requirements-dev.txt",
    "setup.py", "setup.cfg", "package.json", "Pipfile", "environment.yml",
]
_CODE_EXT = {".py", ".js", ".ts", ".jsx", ".tsx"}
_SYMBOL_RE = re.compile(r"^\s*(?:export\s+)?(?:async\s+)?(?:def|class|function)\s+([A-Za-z_]\w+)", re.M)


# ─── Parsing the report ───────────────────────────────────────────────────────

def _explanation_only(report: str) -> str:
    """Analyse only the architecture report, not the demo-script prose after it."""
    return re.split(r"^#{1,6}\s+Demo Script", report, flags=re.M)[0]


def _section(report: str, *keywords: str) -> str:
    """Return the body of the first heading (any level) whose title contains all keywords.

    The LLM is inconsistent about heading level — one run emits `## 2. Tech stack`,
    another `# Tech stack`. Match any number of leading `#`.
    """
    blocks = re.split(r"^#{1,6}\s+", report, flags=re.M)
    for block in blocks[1:]:
        title = block.splitlines()[0].lower()
        if all(k in title for k in keywords):
            return block
    return ""


def _claimed_libs(report: str) -> list[str]:
    """Library names from the Tech stack bullets (the token before the first ':')."""
    body = _section(report, "tech stack") or _section(report, "stack")
    libs = []
    for line in body.splitlines()[1:]:
        m = re.match(r"\s*[*\-]\s+(.+)", line)
        if not m:
            continue
        name = re.split(r"[:\-—(]", m.group(1), 1)[0]
        name = name.strip().strip("`*").strip()
        if name:
            libs.append(name)
    return libs


def _claimed_files(report: str) -> list[str]:
    """Filenames from the first column of the file-functionality table."""
    body = _section(report, "file")
    files = []
    for line in body.splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not cells:
            continue
        first = cells[0].strip("`* ")
        low = first.lower()
        if low in ("file", "") or set(first) <= {"-", ":", " "}:  # header / separator
            continue
        if "." in first or "/" in first:  # looks like a real path/filename
            files.append(first)
    return files


def _run_section(report: str) -> str:
    return _section(report, "run")


# ─── Reading ground truth from the target ─────────────────────────────────────

def _dep_blob(root: pathlib.Path) -> str:
    parts = []
    for name in _DEP_FILES:
        p = root / name
        if p.exists():
            parts.append(p.read_text(encoding="utf-8", errors="replace").lower())
    return "\n".join(parts)


def _scan_repo(root: pathlib.Path):
    """Return (set of lowercased basenames, set of code symbol names)."""
    basenames, symbols = set(), set()
    for f in root.rglob("*"):
        if any(s in f.parts for s in SKIP_DIRS) or not f.is_file():
            continue
        basenames.add(f.name.lower())
        if f.suffix in _CODE_EXT:
            try:
                symbols.update(_SYMBOL_RE.findall(f.read_text(encoding="utf-8", errors="replace")))
            except Exception:
                pass
    return basenames, symbols


def _norm(s: str) -> str:
    return s.lower().replace("-", "").replace("_", "")


# ─── Checks ───────────────────────────────────────────────────────────────────

def grade(report_text: str, target: pathlib.Path) -> dict:
    report = _explanation_only(report_text)
    dep_blob = _dep_blob(target)
    basenames, symbols = _scan_repo(target)
    norm_blob = _norm(dep_blob)
    checks = []

    # 1. file_grounding — claimed files must exist (match by basename).
    files = _claimed_files(report)
    missing_files = [f for f in files if pathlib.Path(f).name.lower() not in basenames]
    checks.append(_check(
        "file_grounding", len(files) - len(missing_files), len(files),
        advisory=False, offenders=missing_files, noun="files cited but not found"))

    # 2. dep_grounding — claimed libraries must appear in a real manifest.
    libs = _claimed_libs(report)
    bad_libs = [l for l in libs if _norm(l) not in norm_blob]
    checks.append(_check(
        "dep_grounding", len(libs) - len(bad_libs), len(libs),
        advisory=False, offenders=bad_libs, noun="libraries not in any manifest"))

    # 3. run_command — the run section must reference a real module/script/file.
    checks.append(_run_check(_run_section(report), basenames, target))

    # 4. concrete_symbols (advisory) — report should name real funcs/classes.
    cited = set(re.findall(r"`([A-Za-z_]\w+)`", report))
    real_cited = cited & symbols
    checks.append(_check(
        "concrete_symbols", len(real_cited), max(3, 1),
        advisory=True, offenders=[], noun="",
        note=f"{len(real_cited)} real symbol(s) cited" + (f": {', '.join(sorted(real_cited)[:6])}" if real_cited else "")))

    hard = [c for c in checks if not c["advisory"]]
    passed_hard = sum(c["passed"] for c in hard)
    return {"checks": checks, "score": passed_hard, "max": len(hard),
            "ok": passed_hard == len(hard)}


def _check(name, matched, total, *, advisory, offenders, noun, note=None):
    ratio = matched / total if total else 1.0
    passed = ratio >= 0.8 and (total > 0 or advisory)
    if note is None:
        note = f"{matched}/{total} grounded"
        if offenders:
            note += f"  ✗ {noun}: {', '.join(offenders)}"
    return {"name": name, "passed": passed, "advisory": advisory, "note": note}


def _run_check(run_body, basenames, target):
    # Real if any token names an existing file (e.g. `app/streamlit_app.py`) or a
    # dotted module whose last component is a real .py file (`-m pkg.main` → main.py).
    real = False
    for tok in re.findall(r"[\w./\\-]+", run_body):
        name = tok.replace("\\", "/").rstrip("/").split("/")[-1].lower()  # path basename
        candidates = {name}
        if "/" not in tok and "\\" not in tok and "." in tok:  # dotted module path
            candidates.add(tok.split(".")[-1].lower() + ".py")
        if candidates & basenames:
            real = True
            break
    passed = real and bool(run_body.strip())
    note = "run command references a real entry point" if passed else \
           "✗ no real module/script/file referenced in 'how to run'"
    return {"name": "run_command", "passed": passed, "advisory": False, "note": note}


# ─── CLI ──────────────────────────────────────────────────────────────────────

def _target_from_report(report_text: str) -> str | None:
    m = re.search(r"\*\*Target:\*\*\s*`?([^`\n]+?)`?\s*$", report_text, flags=re.M)
    return m.group(1).strip() if m else None


def main():
    root = pathlib.Path(__file__).parent.parent.parent
    if len(sys.argv) >= 3:
        report_path, target = pathlib.Path(sys.argv[1]), sys.argv[2]
    else:
        report_path = pathlib.Path(sys.argv[1]) if len(sys.argv) == 2 else root / "outputs" / "generated_report.md"
        target = None

    if not report_path.exists():
        print(f"ERROR: report not found: {report_path}")
        sys.exit(2)
    report_text = report_path.read_text(encoding="utf-8", errors="replace")
    target = target or _target_from_report(report_text)
    if not target:
        print("ERROR: target not given and not found in report (**Target:** line).")
        sys.exit(2)

    target_path = pathlib.Path(target).resolve()
    if not target_path.exists():
        print(f"ERROR: target path does not exist: {target_path}")
        sys.exit(2)

    result = grade(report_text, target_path)

    print(f"\n{'='*64}")
    print(f"GROUNDING EVAL  ·  report: {report_path.name}  ·  target: {target_path}")
    print(f"{'='*64}")
    for c in result["checks"]:
        tag = "PASS" if c["passed"] else ("WARN" if c["advisory"] else "FAIL")
        flag = " (advisory)" if c["advisory"] else ""
        print(f"  [{tag}] {c['name']}{flag}: {c['note']}")
    print(f"{'-'*64}")
    print(f"  SCORE: {result['score']}/{result['max']} hard checks passed  "
          f"→ {'OK' if result['ok'] else 'NEEDS WORK'}")
    print(f"{'='*64}\n")
    sys.exit(0 if result["ok"] else 1)


if __name__ == "__main__":
    main()
