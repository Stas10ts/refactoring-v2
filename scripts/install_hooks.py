import shutil
from pathlib import Path

root = Path(__file__).resolve().parents[1]
target = root / ".git" / "hooks" / "pre-commit"
shutil.copyfile(root / "hooks" / "pre-commit", target)
target.chmod(0o755)
print("Hook installed")
