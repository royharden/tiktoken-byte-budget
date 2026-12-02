"""Run the bounded suite and prove the character-count mutation is killed."""

from pathlib import Path
import subprocess
import sys
import tempfile


root = Path(__file__).resolve().parent
normal = subprocess.run([sys.executable, "-B", "test_budget.py"], cwd=root)
if normal.returncode:
    raise SystemExit(normal.returncode)
source = (root / "budget.py").read_text(encoding="utf-8")
original = "count = len(encoding.encode(document.text))"
assert source.count(original) == 1
with tempfile.TemporaryDirectory(prefix="mutation-", dir=root) as directory:
    target = Path(directory)
    (target / "budget.py").write_text(
        source.replace(original, "count = len(document.text)"), encoding="utf-8"
    )
    (target / "test_budget.py").write_text(
        (root / "test_budget.py").read_text(encoding="utf-8"), encoding="utf-8"
    )
    mutation = subprocess.run(
        [sys.executable, "-B", "test_budget.py", "BudgetTests.test_unicode_budget"],
        cwd=target, capture_output=True, text=True,
    )
    print(mutation.stdout + mutation.stderr)
    if mutation.returncode != 1 or "FAIL: test_unicode_budget" not in mutation.stderr:
        raise SystemExit("FAIL: expected Unicode assertion did not kill mutation")
print("PASS: normal suite; character-count mutation killed by Unicode budget assertion")
