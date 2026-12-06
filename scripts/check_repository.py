"""Check tracked delivery paths and obvious secret formats without printing file content."""

from pathlib import Path
import re
import subprocess
import sys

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
    if "--history" in sys.argv:
        objects = (
            subprocess.check_output(["git", "rev-list", "--objects", "--all"], cwd=ROOT).decode().splitlines()
        )
        findings = []
        blobs = 0
        local_secrets = []
        env = ROOT / ".env"
        if env.exists():
            for line in env.read_text(encoding="utf-8-sig").splitlines():
                key, sep, value = line.partition("=")
                value = value.strip().strip("\"'")
                if sep and ("PASSWORD" in key or "API_KEY" in key) and len(value) >= 12:
                    local_secrets.append(value.encode())
        process = subprocess.Popen(
            ["git", "cat-file", "--batch"], cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE
        )
        try:
            for entry in objects:
                oid, _, name = entry.partition(" ")
                process.stdin.write((oid + "\n").encode())
                process.stdin.flush()
                header = process.stdout.readline().split()
                size = int(header[2])
                body = process.stdout.read(size)
                process.stdout.read(1)
                if header[1] != b"blob":
                    continue
                blobs += 1
                path = Path(name)
                forbidden = (
                    path.name == ".env"
                    or ".sqlite" in path.name
                    or name.startswith(("data/raw/", "data/processed/"))
                )
                if (
                    forbidden
                    or any(pattern.search(body) for pattern in PATTERNS)
                    or any(secret in body for secret in local_secrets)
                ):
                    findings.append(name or oid)
        finally:
            process.stdin.close()
            process.stdout.close()
            process.wait(timeout=10)
        if findings:
            raise SystemExit("History check failed for paths/objects: " + ", ".join(sorted(set(findings))))
        print(
            f"PASS: {blobs} historical blobs scanned for excluded private data, obvious tokens and current local credential values; no matches. Heuristic audit, not a guarantee of absence."
        )
