import pathlib
import re
from crewai.tools import tool

SKIP_DIRS = {".venv", "__pycache__", ".git", "node_modules", ".mypy_cache",
             ".pytest_cache", "dist", "build", ".next", ".idea", ".vscode"}

# ─── Target-relative path resolution ──────────────────────────────────────────
# BUG FIX: tools used to resolve relative paths (and the read_file fallback)
# against the current working directory. When the agent was run from one folder
# but pointed at a project in another, list_files emitted paths relative to the
# TARGET while read_file resolved them against CWD — so it read the wrong files
# (or nothing) on every external project. We now anchor all relative paths to a
# single project root, set once per run via set_project_root().
_PROJECT_ROOT = pathlib.Path.cwd()


def set_project_root(path: str) -> None:
    """Anchor for every relative path the tools receive. Call once before kickoff."""
    global _PROJECT_ROOT
    _PROJECT_ROOT = pathlib.Path(path).resolve()


def _resolve(path_str: str) -> pathlib.Path:
    """Absolute paths are honoured as-is; relative paths anchor to the target root."""
    p = pathlib.Path(path_str)
    return p.resolve() if p.is_absolute() else (_PROJECT_ROOT / p).resolve()


@tool("list_files")
def list_files(directory: str) -> str:
    """
    List all files and folders in a directory up to 4 levels deep.
    Use this to understand the full structure of a codebase.
    Input: an absolute or relative directory path.
    """
    base = _resolve(directory)
    if not base.exists():
        return f"ERROR: path does not exist: {base}"

    lines = [f"Directory tree for: {base}", ""]

    def _walk(path: pathlib.Path, prefix: str, depth: int):
        if depth > 4:
            return
        try:
            entries = sorted(path.iterdir())
        except PermissionError:
            return
        for item in entries:
            if item.name in SKIP_DIRS:
                continue
            # Show relative path from base so agents can use it directly in read_file
            rel = item.relative_to(base)
            if item.is_dir():
                lines.append(f"{prefix}[DIR]  {rel}/")
                _walk(item, prefix + "    ", depth + 1)
            else:
                lines.append(f"{prefix}[FILE] {rel}")

    _walk(base, "  ", 1)
    return "\n".join(lines)


@tool("read_file")
def read_file(file_path: str) -> str:
    """
    Read the contents of a source file (first 100 lines).
    Input: a relative path from the project root (e.g. src/codebase_explainer/main.py)
    or an absolute path. For more content use search_pattern to find specific sections.
    """
    path = _resolve(file_path)
    if not path.exists():
        # Fallback: search for the filename anywhere under the target project root
        matches = [p for p in _PROJECT_ROOT.rglob(pathlib.Path(file_path).name)
                   if not any(s in p.parts for s in SKIP_DIRS)]
        if matches:
            path = matches[0]
        else:
            return (
                f"ERROR: file not found: {file_path}\n"
                f"Tip: use the relative path shown by list_files, e.g. src/package/file.py"
            )
    if path.stat().st_size > 200_000:
        return (
            f"File too large ({path.stat().st_size // 1024} KB) — "
            "use search_pattern to find specific sections instead."
        )
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except Exception as e:
        return f"ERROR reading file: {e}"

    cap = 100
    content = "\n".join(lines[:cap])
    if len(lines) > cap:
        content += f"\n\n[{len(lines) - cap} more lines — use search_pattern to find specific functions/classes]"
    return content


@tool("search_pattern")
def search_pattern(query: str) -> str:
    """
    Search for a keyword or pattern across source files in a directory.
    Useful for finding where functions, classes, or imports are defined.
    Input format: "keyword::directory"  e.g. "class Agent::./src"
    Searches .py, .js, .ts, .jsx, .tsx files. Returns up to 60 matches.
    If no '::' provided, searches current working directory.
    """
    if "::" in query:
        pattern, directory = query.split("::", 1)
    else:
        pattern, directory = query, "."

    base = _resolve(directory)
    results = []
    extensions = {".py", ".js", ".ts", ".jsx", ".tsx"}

    for f in base.rglob("*"):
        if any(s in f.parts for s in SKIP_DIRS):
            continue
        if f.suffix not in extensions:
            continue
        try:
            for i, line in enumerate(
                f.read_text(encoding="utf-8", errors="replace").splitlines(), 1
            ):
                if pattern.lower() in line.lower():
                    results.append(f"{f.relative_to(base)}:{i}  {line.strip()}")
        except Exception:
            continue

    if not results:
        return f"No matches for '{pattern}' in {base}"
    return "\n".join(results[:60])


@tool("find_endpoints")
def find_endpoints(directory: str) -> str:
    """
    Scan a project for API route/endpoint definitions across common frameworks.
    Detects: FastAPI (@app.get/post/put/delete, @router.*),
             Flask (@app.route, @blueprint.route),
             Express (app.get/post/put/delete, router.*),
             Django (path(), re_path(), url()).
    Input: directory path to scan.
    Returns a table of discovered endpoints with method, path, file, and line number.
    """
    base = _resolve(directory)

    patterns = [
        ("FastAPI/Flask", re.compile(
            r'@(?:app|router|blueprint)\.(get|post|put|delete|patch|route)\s*\(["\']([^"\']+)["\']',
            re.IGNORECASE
        )),
        ("Express", re.compile(
            r'(?:app|router)\.(get|post|put|delete|patch)\s*\(["\']([^"\']+)["\']',
            re.IGNORECASE
        )),
        ("Django", re.compile(
            r'(?:path|re_path|url)\s*\(["\']([^"\']*)["\']',
            re.IGNORECASE
        )),
    ]

    rows = []
    extensions = {".py", ".js", ".ts", ".jsx", ".tsx"}

    for f in base.rglob("*"):
        if any(s in f.parts for s in SKIP_DIRS):
            continue
        if f.suffix not in extensions:
            continue
        try:
            content = f.read_text(encoding="utf-8", errors="replace")
            for framework, pat in patterns:
                for m in pat.finditer(content):
                    line_no = content[: m.start()].count("\n") + 1
                    groups = m.groups()
                    if framework == "Django":
                        method, path_str = "ANY", groups[0]
                    else:
                        method, path_str = groups[0].upper(), groups[1]
                    rows.append(
                        f"| {method:<8} | {path_str:<35} | {f.relative_to(base)}:{line_no} |"
                    )
        except Exception:
            continue

    if not rows:
        return "No API endpoints detected (project may not be a web server, or routes use a pattern not covered)."

    header = "| Method   | Path                                | File:Line                            |"
    sep    = "|----------|-------------------------------------|--------------------------------------|"
    return "\n".join([header, sep] + rows[:80])


@tool("read_dependency_files")
def read_dependency_files(directory: str) -> str:
    """
    Read all dependency and configuration files in a project:
    requirements.txt, pyproject.toml, setup.py, package.json,
    Dockerfile, docker-compose.yml, .env.example, Makefile.
    Input: project root directory.
    Returns the contents of every found config file, labelled.
    """
    base = _resolve(directory)
    targets = [
        "requirements.txt", "requirements-dev.txt", "pyproject.toml",
        "setup.py", "setup.cfg", "package.json",
        "Dockerfile", "docker-compose.yml", "docker-compose.yaml",
        ".env.example", "Makefile",
    ]

    found = []
    for name in targets:
        path = base / name
        if path.exists():
            try:
                lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
                body = "\n".join(lines[:300])
                if len(lines) > 300:
                    body += f"\n\n[... {len(lines)-300} more lines truncated ...]"
                found.append(f"### {name}\n```\n{body}\n```")
            except Exception as e:
                found.append(f"### {name}\nERROR: {e}")

    if not found:
        return "No standard dependency/config files found in project root."
    return "\n\n".join(found)
