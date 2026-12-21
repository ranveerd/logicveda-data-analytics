
from pathlib import Path
import re

ROOT = Path(".")
EXCLUDED_DIRS = {".git", ".venv", "dataset", "__pycache__"}
EXCLUDED_FILES = {"civicpulse.duckdb"}
MAX_FILE_SIZE_BYTES = 1_000_000

PATTERNS = re.compile(
    r"\b(CONSUMER|MOBILE|PHONE|ADDRESS)\b",
    re.IGNORECASE
)

TEXT_EXTENSIONS = {
    ".py", ".sql", ".md", ".txt", ".csv", ".json",
    ".yaml", ".yml", ".toml", ".ini", ".log",
    ".html", ".js", ".css"
}

print("PERSONAL FIELD NAME AUDIT")
print("=" * 55)

hits = 0

for path in ROOT.rglob("*"):
    if not path.is_file():
        continue

    if any(part in EXCLUDED_DIRS for part in path.parts):
        continue

    if path.name in EXCLUDED_FILES:
        continue

    if path.suffix.lower() not in TEXT_EXTENSIONS:
        continue
        
    if path.stat().st_size > MAX_FILE_SIZE_BYTES:
        print(f"Skipped large file: {path}")
        continue

    try:
        content = path.read_text(encoding="utf-8", errors="ignore")

        for line_number, line in enumerate(content.splitlines(), 1):
            matches = PATTERNS.findall(line)
            if matches:
                print(
                    f"{path}:{line_number}: "
                    f"{', '.join(sorted(set(matches)))}"
                )
                hits += 1

    except OSError:
        print("Could not read:", path)

print("=" * 55)
print("Total matching lines:", hits)
