import ast
import json
import subprocess
import sys
from pathlib import Path

from radon.complexity import cc_visit


def measure(root: Path) -> None:
    files = [root / "app.py", *sorted((root / "delivery").glob("*.py"))]
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "ruff",
            "check",
            "--isolated",
            "--select",
            "E,F,I,UP,B,SIM,C90",
            "--output-format",
            "json",
            *map(str, files),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    blocks = [block for file in files for block in cc_visit(file.read_text("utf-8"))]
    print(len(json.loads(result.stdout)), max(b.complexity for b in blocks), len(files))
    for file in files:
        ast.parse(file.read_text("utf-8"))


if __name__ == "__main__":
    measure(Path(sys.argv[1] if len(sys.argv) > 1 else "."))
