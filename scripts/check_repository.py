"""Check tracked delivery paths and obvious secret formats without printing file content."""

from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PATTERNS = [
    re.compile(rb"\bgh[pousr]_[A-Za-z0-9]{30,}"),
    re.compile(rb"\bsk-(?:proj-)?[A-Za-z0-9_-]{24,}"),
    re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
]


if __name__ == "__main__":
    paths = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0")
    errors = []
    for name in filter(None, paths):
        p = Path(name)
        if any(part in {".venv", "node_modules", "__pycache__", ".pytest_cache"} for part in p.parts):
            errors.append(name)
        if p.name == ".env" or ".sqlite" in p.name or name.startswith(("data/raw/", "data/processed/")):
            errors.append(name)
        body = (ROOT / p).read_bytes()
        if len(body) > 50 * 1024 * 1024 or any(regex.search(body) for regex in PATTERNS):
            errors.append(name)
    if errors:
        raise SystemExit("Repository check failed for paths: " + ", ".join(sorted(set(errors))))
    print(
        f"PASS: checked {len(list(filter(None, paths)))} tracked files; no excluded runtime data or obvious secret formats found."
    )
