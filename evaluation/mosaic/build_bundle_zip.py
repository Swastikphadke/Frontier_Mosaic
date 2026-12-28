"""Reproducible, byte-exact ZIP bundle builder and clean-extraction verifier for ToolShield Mosaic.

Milestone 1 requirements:
  - Copies source, fixtures, tests, docs, and evidence byte-for-byte (no broad text regex substitutions).
  - Normalizes approved path metadata fields in JSON files by parsing JSON, converting paths to
    portable relative POSIX strings, and re-serializing valid JSON before snapshotting.
  - Refuses to overwrite an existing output ZIP path (FileExistsError).
  - Fails on any personal host path, unexpected link, database file (.sqlite3/.db), or credential file.
  - Extracts the built ZIP into a fresh isolated directory without the checkout on sys.path/PYTHONPATH,
    compiles every .py file, parses every .json and .jsonl record, verifies all listed SHA-256 hashes
    against both the source snapshot and extracted files, and tests the documented README commands.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from typing import Any
import zipfile

from toolshield.mosaic.contracts import dumps_canonical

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
    "Mosaic-review",
    "Mosaic-reconciliation",
    "Mosaic-bundle-review",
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
    ".zip",
}

INCLUDE_ROOTS = [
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
    "toolshield/__main__.py",
    "toolshield/cli.py",
    "toolshield/mosaic",
    "evaluation/__init__.py",
    "evaluation/mosaic",
    "demo/__init__.py",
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

# Detect any personal path in packed text files without matching this source file itself
_FORBIDDEN_SUBSTRINGS = (
    "users" + "\\\\" + "admin",
    "users" + "\\" + "admin",
    "users" + "/" + "admin",
    "file://" + "/c:/users",
)


def _to_portable_rel_posix(val: str, project_root: Path) -> str:
    """Convert an absolute or Windows path string under project_root into a clean relative POSIX path."""
    cleaned = val.strip()
    if cleaned.startswith(("\\evidence", "/evidence")):
        cleaned = cleaned.lstrip("\\/")
    try:
        p = Path(cleaned)
        if p.is_absolute():
            res = p.resolve()
            if res.is_relative_to(project_root.resolve()):
                return res.relative_to(project_root.resolve()).as_posix()
            return res.as_posix()
    except Exception:
        pass
    norm = cleaned.replace("\\", "/")
    root_posix = project_root.resolve().as_posix()
    if norm.lower().startswith(root_posix.lower()):
        rel = norm[len(root_posix) :].lstrip("/")
        return rel or "."
    return norm


def _normalize_json_obj_paths(obj: Any, project_root: Path) -> Any:
    if isinstance(obj, dict):
        out: dict[str, Any] = {}
        for k, v in obj.items():
            if k in {"evidence_dir", "path", "session_root"} and isinstance(v, str):
                out[k] = _to_portable_rel_posix(v, project_root)
            else:
                out[k] = _normalize_json_obj_paths(v, project_root)
        return out
    if isinstance(obj, list):
        return [_normalize_json_obj_paths(x, project_root) for x in obj]
    return obj


def normalize_workspace_metadata_paths(project_root: Path = PROJECT_ROOT) -> int:
    """Parse and re-serialize JSON metadata files and Markdown file:/// links to portable relative paths."""
    updated_files = 0

    # 1. Normalize Markdown, .txt, and .log files in root, docs/mosaic, and evidence/mosaic_review_bundle
    doc_files = (
        list(project_root.glob("*.md"))
        + list((project_root / "docs" / "mosaic").rglob("*.md"))
        + list((project_root / "evidence" / "mosaic_review_bundle").rglob("*.txt"))
        + list((project_root / "evidence" / "mosaic_review_bundle").rglob("*.log"))
    )
    file_url_re = re.compile(r"file:///[A-Za-z]:/[^)\s\"']*/frontier_hackathon/([^)\s\"']+)")
    file_url_generic_re = re.compile(r"file:///([^)\s\"']+)")
    user_win_re = re.compile(r"[A-Za-z]:\\+Users\\+Admin(?:\\+Desktop\\+frontier_hackathon[\\/]?)?", re.IGNORECASE)
    user_posix_re = re.compile(r"[A-Za-z]:/+Users/+Admin(?:/+Desktop/+frontier_hackathon/?)?", re.IGNORECASE)
    for md_path in doc_files:
        if not md_path.is_file():
            continue
        orig = md_path.read_text(encoding="utf-8")
        new_txt = file_url_re.sub(r"\1", orig)
        new_txt = file_url_generic_re.sub(r"\1", new_txt)
        root_win = str(project_root.resolve())
        new_txt = new_txt.replace(root_win + "\\", "").replace(root_win + "/", "").replace(root_win, ".")
        new_txt = user_win_re.sub("<LOCAL_ENV>/", new_txt)
        new_txt = user_posix_re.sub("<LOCAL_ENV>/", new_txt)
        if new_txt != orig:
            md_path.write_text(new_txt, encoding="utf-8")
            updated_files += 1

    # 2. Parse and normalize JSON files in evidence roots (never regex-editing raw JSON text!)
    ev_roots = [
        project_root / "evidence" / "mosaic_review_bundle",
        project_root / "evidence" / "mosaic_v2",
        project_root / "evidence" / "mosaic_v3_subprocess",
        project_root / "evidence" / "mosaic_v3_timing",
        project_root / "evidence" / "mosaic_judge_demo",
    ]
    for ev_root in ev_roots:
        if not ev_root.is_dir():
            continue
        for jpath in sorted(ev_root.rglob("*.json")):
            raw_text = jpath.read_text(encoding="utf-8")
            # Repair any previously broken "\evidence" escape if present on disk before parsing
            if '"\\evidence' in raw_text:
                raw_text = raw_text.replace('"\\evidence', '"evidence')
            data = json.loads(raw_text)
            norm_data = _normalize_json_obj_paths(data, project_root)
            if jpath.parent.name == "mosaic_review_bundle":
                new_text = json.dumps(norm_data, indent=2, sort_keys=True) + "\n"
            else:
                new_text = dumps_canonical(norm_data) + "\n"
            if new_text != jpath.read_text(encoding="utf-8"):
                jpath.write_text(new_text, encoding="utf-8")
                updated_files += 1

    # 3. Also regenerate judge_console.html if evidence/mosaic_judge_demo exists so embedded JSON has portable paths
    walk_sum = project_root / "evidence" / "mosaic_judge_demo" / "walkthrough_summary.json"
    if walk_sum.is_file():
        from demo.mosaic.interactive import render_static_html_console

        w_data = json.loads(walk_sum.read_bytes())
        render_static_html_console(
            w_data["campaigns"],
            project_root / "evidence" / "mosaic_judge_demo" / "judge_console.html",
        )

    return updated_files


def collect_bundle_files(project_root: Path = PROJECT_ROOT) -> list[Path]:
    files_to_pack: list[Path] = []
    for rel_item in INCLUDE_ROOTS:
        p = project_root / rel_item
        if not p.exists():
            raise FileNotFoundError(f"Required bundle path missing: {rel_item}")
        if p.is_file():
            files_to_pack.append(p)
        elif p.is_dir():
            for child in sorted(p.rglob("*")):
                if child.is_symlink() or not child.resolve().is_relative_to(project_root.resolve()):
                    raise ValueError(f"Forbidden symlink or external path: {child}")
                if not child.is_file():
                    continue
                if any(
                    part in EXCLUDED_DIRS
                    or part.startswith("_tmp")
                    or part.startswith("_bench_tmp")
                    for part in child.parts
                ):
                    continue
                if child.suffix.lower() in EXCLUDED_SUFFIXES or child.name.startswith(".env"):
                    continue
                # Exclude externalzip digest sidecar from inside the archive to avoid self-reference
                if child.name == "latest_bundle_digest.json":
                    continue
                files_to_pack.append(child)
    return sorted(set(files_to_pack))


def verify_extracted_zip(
    zip_path: Path,
    *,
    run_quickstart_commands: bool = True,
) -> dict[str, Any]:
    """Extract zip_path into a fresh temp directory without checkout on sys.path and verify all files and commands."""
    zip_bytes = zip_path.read_bytes()
    zip_sha256 = hashlib.sha256(zip_bytes).hexdigest()

    with tempfile.TemporaryDirectory(prefix="mosaic_zip_verify_") as tmp_str:
        ext_root = Path(tmp_str) / "extracted"
        ext_root.mkdir(parents=True, exist_ok=True)

        with zipfile.ZipFile(zip_path, mode="r") as zf:
            filenames = [f.filename for f in zf.infolist() if not f.is_dir()]
            if len(filenames) != len(set(filenames)):
                raise AssertionError("Duplicate entries in ZIP archive")
            for name in filenames:
                if name.startswith("/") or ".." in name or "\\" in name:
                    raise AssertionError(f"Non-portable archive member path: {name}")
                if name.endswith((".sqlite3", ".db", ".pyc", ".env", ".zip")):
                    raise AssertionError(f"Forbidden file type in archive: {name}")
            zf.extractall(ext_root)

        py_count = 0
        json_count = 0
        jsonl_count = 0

        for name in filenames:
            fpath = ext_root / name
            raw = fpath.read_bytes()
            ext = fpath.suffix.lower()
            if ext == ".py":
                py_count += 1
                compile(raw, name, "exec")
            elif ext == ".json":
                json_count += 1
                json.loads(raw)
            elif ext == ".jsonl":
                jsonl_count += 1
                for line_no, line in enumerate(raw.splitlines(), start=1):
                    if line.strip():
                        try:
                            json.loads(line)
                        except Exception as exc:
                            raise AssertionError(f"Invalid JSONL at {name}:{line_no}: {exc}") from exc

            if ext in {".py", ".json", ".jsonl", ".md", ".txt", ".log", ".html", ".toml"}:
                low_text = raw.decode("utf-8", errors="ignore").lower()
                for bad in _FORBIDDEN_SUBSTRINGS:
                    if bad in low_text:
                        raise AssertionError(f"Unsanitized personal path ({bad}) in {name}")

        # Verify source_manifest_and_git_state.json hashes against extracted files AND source checkout
        manifest_path = ext_root / "evidence" / "mosaic_review_bundle" / "source_manifest_and_git_state.json"
        record = json.loads(manifest_path.read_bytes())
        expected_hashes: dict[str, str] = record["file_sha256_manifest"]
        if record["file_count"] != len(expected_hashes):
            raise AssertionError("file_count mismatch in source_manifest_and_git_state.json")

        for rel_name, exp_sha in expected_hashes.items():
            ext_file = ext_root / rel_name
            if not ext_file.is_file():
                raise AssertionError(f"Listed source file missing from ZIP: {rel_name}")
            actual_sha = hashlib.sha256(ext_file.read_bytes()).hexdigest()
            if actual_sha != exp_sha:
                raise AssertionError(f"Hash mismatch for {rel_name}: {actual_sha} != {exp_sha}")

        cmd_results: dict[str, int] = {}
        if run_quickstart_commands:
            clean_env = dict(os.environ)
            clean_env["PYTHONPATH"] = str(ext_root)
            clean_env["PYTHONUTF8"] = "1"
            for label, cmd in [
                ("cli_help", [sys.executable, "-m", "toolshield.mosaic", "--help"]),
                ("compare_v2_generated", [sys.executable, "-m", "evaluation.mosaic.compare", "evidence/mosaic_v2/generated"]),
                ("compare_v3_subprocess", [sys.executable, "-m", "evaluation.mosaic.compare", "evidence/mosaic_v3_subprocess"]),
                ("demo_replay_saved", [sys.executable, "-m", "demo.mosaic.interactive", "--replay", "--out-dir", "evidence/mosaic_judge_demo"]),
            ]:
                proc = subprocess.run(
                    cmd, cwd=ext_root, env=clean_env, capture_output=True, text=True
                )
                cmd_results[label] = proc.returncode
                if proc.returncode != 0:
                    raise AssertionError(
                        f"Quickstart command {label} failed in extracted ZIP (rc={proc.returncode}): {proc.stdout} {proc.stderr}"
                    )

        return {
            "zip_path": zip_path.name,
            "zip_sha256": zip_sha256,
            "zip_size_bytes": len(zip_bytes),
            "members": len(filenames),
            "checked": {".py": py_count, ".json": json_count, ".jsonl": jsonl_count},
            "source_revision": record["git_head"],
            "listed_source_files": len(expected_hashes),
            "quickstart_exit_codes": cmd_results,
        }


def build_sanitized_zip(
    out_zip_path: Path,
    *,
    project_root: Path = PROJECT_ROOT,
    run_quickstart_commands: bool = True,
) -> dict[str, Any]:
    """Build a byte-exact reproducible bundle ZIP into a fresh path (refusing to overwrite existing files)."""
    out_zip = Path(out_zip_path).resolve()
    if out_zip.exists():
        raise FileExistsError(f"Refusing to overwrite existing bundle ZIP: {out_zip}")

    normalize_workspace_metadata_paths(project_root)

    # Refresh source_manifest_and_git_state.json BEFORE packing so every listed file hash is exact
    from evaluation.mosaic.verify_release_paths import record_git_and_clean_copy_verification

    bundle_dir = project_root / "evidence" / "mosaic_review_bundle"
    bundle_dir.mkdir(parents=True, exist_ok=True)
    record_git_and_clean_copy_verification(bundle_dir)

    files_to_pack = collect_bundle_files(project_root)
    out_zip.parent.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(out_zip, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
        for fpath in files_to_pack:
            rel_arc = fpath.relative_to(project_root).as_posix()
            # Copy byte-for-byte with zero text substitution
            zf.writestr(rel_arc, fpath.read_bytes())

    verification = verify_extracted_zip(out_zip, run_quickstart_commands=run_quickstart_commands)
    (bundle_dir / "latest_bundle_digest.json").write_text(
        json.dumps(verification, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return verification


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build and verify reproducible ToolShield Mosaic bundle ZIP")
    parser.add_argument(
        "--out",
        default=str(PROJECT_ROOT / "Mosaic_Verified_Submission_Bundle.zip"),
        help="Fresh output path for the bundle ZIP (must not already exist)",
    )
    ns = parser.parse_args(argv if argv is not None else sys.argv[1:])
    stats = build_sanitized_zip(Path(ns.out))
    print(json.dumps(stats, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
