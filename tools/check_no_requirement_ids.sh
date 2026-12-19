#!/usr/bin/env bash
# Requirement identifiers (FR-7, TR-28, §2.4) are how this project's documents refer to
# themselves. They mean nothing to a member reading a page, so they never appear in the
# interface. Code comments, docstrings, and template comments keep them: that is where they
# earn their place. This checks the text a browser renders and every other string in the code,
# since any of them can reach a page. A management command's `help` is read at a terminal, by
# whoever runs it, and a configuration error goes to the server's log, so both may cite them;
# tests and migrations are never shown to anyone.
set -uo pipefail
cd "$(dirname "$0")/.."
python3 - <<'PY'
import ast, pathlib, re, sys

PATTERN = re.compile(r"(FR|TR)-\d|§\d")
COMMENTS = re.compile(r"\{%\s*comment\s*%\}.*?\{%\s*endcomment\s*%\}|\{#.*?#\}|<!--.*?-->", re.S)
fail = False

for path in sorted(pathlib.Path("templates").rglob("*.html")):
    for n, line in enumerate(COMMENTS.sub("", path.read_text()).splitlines(), 1):
        if PATTERN.search(line):
            print(f"Requirement identifier in rendered text, {path}:{n}: {line.strip()[:120]}")
            fail = True


LOG_ONLY = {"RuntimeError", "ImproperlyConfigured"}  # a 500 to the person, the text to the log


def allowed(tree, command):
    """The string constants no person reads on a page: docstrings, and a command's help."""
    out = set()
    for node in ast.walk(tree):
        body = getattr(node, "body", None)
        if isinstance(body, list) and body and isinstance(body[0], ast.Expr):
            if isinstance(body[0].value, ast.Constant):
                out.add(id(body[0].value))
        if (
            isinstance(node, ast.Raise)
            and isinstance(node.exc, ast.Call)
            and getattr(node.exc.func, "id", getattr(node.exc.func, "attr", "")) in LOG_ONLY
        ):
            out.update(id(n) for n in ast.walk(node.exc))
        if command and isinstance(node, ast.ClassDef):
            for stmt in node.body:
                if isinstance(stmt, ast.Assign) and any(
                    isinstance(t, ast.Name) and t.id == "help" for t in stmt.targets
                ):
                    out.update(id(n) for n in ast.walk(stmt.value))
    return out


for path in sorted(pathlib.Path("apps").rglob("*.py")):
    if {"migrations", "tests"} & set(path.parts):
        continue
    tree = ast.parse(path.read_text(), str(path))
    skip = allowed(tree, "commands" in path.parts)
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Constant)
            and isinstance(node.value, str)
            and id(node) not in skip
            and PATTERN.search(node.value)
        ):
            print(f"Requirement identifier in a string, {path}:{node.lineno}: {node.value.strip()[:120]}")
            fail = True

if fail:
    sys.exit(1)
print("no-requirement-ids: ok")
PY
