"""Build a single sanitized local ZIP bundle for ToolShield Mosaic.

Includes updated source, tests, fixtures, setup metadata, reports, judge demo
screenshots/console, and relevant synthetic evidence while preserving relative paths
and excluding credentials, environment files, personal host paths, private databases
(.sqlite3), caches, and unrelated material.
"""
from __future__ import annotations

from pathlib import Path
import re
import zipfile

PROJECT_ROOT = Path(__file__).resolve().parents[2]

EXCLUDED_DIRS = {
    ".git",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".venv",
    "venv",
    "node_modules",
}
EXCLUDED_SUFFIXES = {
    ".sqlite3",
    ".sqlite3-wal",
    ".sqlite3-shm",
    ".db",
    ".pyc",
    ".pyo",
    ".env",
    ".pem",
    ".key",
}

PERSONAL_PATH_PATTERNS = [
    re.compile(r"C:\\\\Users\\\\[^\"\\\r\n]+\\\\Desktop\\\\frontier_hackathon[\\\\/]?", re.IGNORECASE),
    re.compile(r"C:\\Users\\[^\"\\\r\n]+\\Desktop\\frontier_hackathon[\\/]", re.IGNORECASE),
    re.compile(r"C:/Users/[^\"/\r\n]+/Desktop/frontier_hackathon/?", re.IGNORECASE),
    re.compile(r"file:///C:/Users/[^\"/\r\n )]+/Desktop/frontier_hackathon/", re.IGNORECASE),
    re.compile(r"C:\\\\Users\\\\Admin[^\r\n\"]*", re.IGNORECASE),
    re.compile(r"C:\\Users\\Admin[^\r\n\"]*", re.IGNORECASE),
    re.compile(r"C:/Users/Admin[^\r\n\" )]*", re.IGNORECASE),
]


def _sanitize_text_bytes(raw: bytes) -> bytes:
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return raw
    for pat in PERSONAL_PATH_PATTERNS[:3]:
        text = pat.sub("", text)
    text = PERSONAL_PATH_PATTERNS[3].sub("", text)
    for pat in PERSONAL_PATH_PATTERNS[4:]:
        text = pat.sub("<LOCAL_WORKSPACE>", text)
    return text.encode("utf-8")


def build_sanitized_zip(out_zip_path: Path) -> dict[str, int]:
    include_roots = [
        "pyproject.toml",
        "README.md",
        "PROJECT_STATUS.md",
        "NEXT_STEPS.md",
        "IMPLEMENTATION_TRACKER.md",
        "TEST_RESULTS.md",
        "ARCHITECTURE.md",
        "DECISION_LOG.md",
        "KNOWN_LIMITATIONS.md",
        "VALIDATION_REPORT.md",
        "toolshield/__init__.py",
        "toolshield/cli.py",
        "toolshield/mosaic",
        "evaluation/mosaic",
        "demo/mosaic",
        "tests/mosaic",
        "docs/mosaic",
        "evidence/mosaic/audit_summary.json",
        "evidence/mosaic_review_bundle",
        "evidence/mosaic_v2",
        "evidence/mosaic_v3_subprocess",
        "evidence/mosaic_v3_timing",
        "evidence/mosaic_judge_demo",
    ]

    files_to_pack: list[Path] = []
    for rel_item in include_roots:
        p = PROJECT_ROOT / rel_item
        if not p.exists():
            continue
        if p.is_file():
            files_to_pack.append(p)
        elif p.is_dir():
            for child in sorted(p.rglob("*")):
                if not child.is_file():
                    continue
                if any(part in EXCLUDED_DIRS or part.startswith("_tmp") or part.startswith("_bench_tmp") for part in child.parts):
                    continue
                if child.suffix.lower() in EXCLUDED_SUFFIXES or child.name.startswith(".env"):
                    continue
                files_to_pack.append(child)

    if out_zip_path.exists():
        out_zip_path.unlink()

    text_exts = {".py", ".json", ".jsonl", ".md", ".txt", ".log", ".html", ".vtt", ".toml"}
    packed_count = 0
    sanitized_count = 0

    with zipfile.ZipFile(out_zip_path, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
        for fpath in sorted(set(files_to_pack)):
            rel_arc = fpath.relative_to(PROJECT_ROOT).as_posix()
            raw = fpath.read_bytes()
            if fpath.suffix.lower() in text_exts:
                cleaned = _sanitize_text_bytes(raw)
                if cleaned != raw:
                    sanitized_count += 1
                raw = cleaned
            zf.writestr(rel_arc, raw)
            packed_count += 1

    # Post-verification of the created archive
    with zipfile.ZipFile(out_zip_path, mode="r") as zf:
        for name in zf.namelist():
            assert not name.startswith("/") and ".." not in name
            assert not name.endswith((".sqlite3", ".db", ".pyc", ".env"))
            if name.endswith((".json", ".jsonl", ".md", ".txt", ".log", ".html")):
                content = zf.read(name).decode("utf-8", errors="ignore")
                assert "C:\\Users\\Admin" not in content and "C:/Users/Admin" not in content, f"Unsanitized path in {name}"

    return {
        "packed_files": packed_count,
        "sanitized_files": sanitized_count,
        "zip_size_bytes": out_zip_path.stat().st_size,
    }


if __name__ == "__main__":
    target_zip = PROJECT_ROOT / "Mosaic_Verified_Submission_Bundle.zip"
    stats = build_sanitized_zip(target_zip)
    print("Built sanitized ZIP:", target_zip, stats)
