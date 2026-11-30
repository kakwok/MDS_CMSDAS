#!/usr/bin/env python3
"""Make student notebooks from the solution notebooks.

Usage (from the repo root, on the solutions branch):
    python3 tools/make_student_notebooks.py solutions/ scripts/

Conventions in the solution notebooks:
  * Code between "# BEGIN SOLUTION" and "# END SOLUTION" lines is replaced by a TODO.
    Text after "BEGIN SOLUTION" becomes the TODO hint, e.g. "# BEGIN SOLUTION: fit an exponential".
  * Cells tagged "solution" (e.g. written answers to questions) are dropped.
  * All outputs and execution counts are cleared.
Cells tagged "new-exercise" / "pending-approval" are kept as they are.
"""
import json
import pathlib
import re
import sys

BEGIN = re.compile(r"^(\s*)# BEGIN SOLUTION:?\s*(.*)$")
END = re.compile(r"^\s*# END SOLUTION\s*$")


def mask_source(lines):
    out, inside = [], False
    for line in lines:
        m = BEGIN.match(line.rstrip("\n"))
        if m and not inside:
            inside = True
            indent, hint = m.group(1), m.group(2) or "your code here"
            out.append(f"{indent}# TODO: {hint}\n")
            out.append(f"{indent}...\n")
            continue
        if END.match(line) and inside:
            inside = False
            continue
        if not inside:
            out.append(line)
    if inside:
        raise ValueError("unterminated BEGIN SOLUTION block")
    if out:
        out[-1] = out[-1].rstrip("\n")
    return out


def convert(src, dst):
    nb = json.loads(src.read_text())
    cells = []
    for cell in nb["cells"]:
        if "solution" in cell.get("metadata", {}).get("tags", []):
            continue
        if cell["cell_type"] == "code":
            cell["source"] = mask_source(cell["source"])
            cell["outputs"] = []
            cell["execution_count"] = None
        cells.append(cell)
    nb["cells"] = cells
    dst.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    src_dir, dst_dir = map(pathlib.Path, sys.argv[1:3])
    dst_dir.mkdir(parents=True, exist_ok=True)
    for src in sorted(src_dir.glob("*.ipynb")):
        convert(src, dst_dir / src.name)
        print(f"{src} -> {dst_dir / src.name}")
