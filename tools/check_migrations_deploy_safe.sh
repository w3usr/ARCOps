#!/usr/bin/env bash
# A deploy migrates the database while the code it replaces is still answering requests, so a
# migration must leave the previous release working (technical addendum A44). This refuses, in any
# migration newer than the ones below, the operations that break it: a column or table dropped or
# renamed, and a new column the old code cannot insert a row without (neither null=True nor a
# db_default). Drop or rename in the release after the code stops using it, and mark that
# migration with a line `# deploy-safe: <why the running code no longer needs it>`.
# Given file paths, it checks those files whatever their number (for testing the guard itself).
set -uo pipefail
cd "$(dirname "$0")/.."
python3 - "$@" <<'PY'
import ast, pathlib, re, sys

# Migrations up to these numbers were written before the rule and are left as they are.
BEFORE_THE_RULE = {"accounts": 30, "comms": 6, "credentials": 15, "events": 17, "ops": 16}
BREAKS = {
    "RemoveField": "drops a column",
    "RenameField": "renames a column",
    "DeleteModel": "drops a table",
    "RenameModel": "renames a table",
    "AlterModelTable": "renames a table",
}


def problems(path: pathlib.Path) -> list[str]:
    text = path.read_text()
    if re.search(r"^\s*# deploy-safe: \S", text, re.M):
        return []
    found = []
    for node in ast.walk(ast.parse(text)):
        if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
            continue
        op = node.func.attr
        if op in BREAKS:
            found.append(f"line {node.lineno}: {op} {BREAKS[op]}")
        elif op == "AddField":
            field = next((k.value for k in node.keywords if k.arg == "field"), None)
            if not isinstance(field, ast.Call):
                continue
            kind = getattr(field.func, "attr", getattr(field.func, "id", ""))
            if kind == "ManyToManyField":
                continue  # a table of its own; the old code never writes it
            kw = {k.arg: k.value for k in field.keywords}
            nullable = isinstance(kw.get("null"), ast.Constant) and kw["null"].value is True
            if not nullable and "db_default" not in kw:
                found.append(
                    f"line {node.lineno}: AddField adds a column the running code cannot insert "
                    "without; give it db_default= or null=True"
                )
    return found


given = [pathlib.Path(p) for p in sys.argv[1:]]
if given:
    files = given
else:
    files = []
    for path in sorted(pathlib.Path("apps").glob("*/migrations/[0-9][0-9][0-9][0-9]_*.py")):
        app, number = path.parts[1], int(path.name[:4])
        if number > BEFORE_THE_RULE.get(app, 0):
            files.append(path)

bad = 0
for path in files:
    for p in problems(path):
        print(f"{path}: {p}")
        bad += 1
if bad:
    print(
        f"\n{bad} migration operation(s) would break the release still running during a deploy "
        "(technical addendum A44)."
    )
    sys.exit(1)
PY
