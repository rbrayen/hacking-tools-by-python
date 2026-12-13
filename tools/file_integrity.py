#!/usr/bin/env python3
"""Create and verify SHA-256 baselines for files you own or administer."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

CHUNK_SIZE = 1024 * 1024
MANIFEST_VERSION = 1


def sha256_file(path: Path) -> str:
    """Return the SHA-256 digest of a file, reading it in small chunks."""
    digest = hashlib.sha256()
    with path.open("rb") as file_handle:
        for chunk in iter(lambda: file_handle.read(CHUNK_SIZE), b""):
            digest.update(chunk)
    return digest.hexdigest()


def collect_hashes(target: Path, excluded: Path | None = None) -> dict[str, str]:
    """Hash a file or every regular, non-symlink file inside a directory."""
    target = target.expanduser().resolve()

    if not target.exists():
        raise FileNotFoundError(f"Target does not exist: {target}")

    if target.is_file():
        candidates = [target]
        root = target.parent
    elif target.is_dir():
        root = target
        candidates = sorted(root.rglob("*"))
    else:
        raise ValueError("Target must be a regular file or directory.")

    results: dict[str, str] = {}
    excluded_resolved = excluded.resolve() if excluded else None

    for candidate in candidates:
        if candidate.is_symlink() or not candidate.is_file():
            continue

        resolved = candidate.resolve()
        if excluded_resolved and resolved == excluded_resolved:
            continue

        relative_name = resolved.relative_to(root).as_posix()
        results[relative_name] = sha256_file(resolved)

    return results


def save_baseline(target: Path, manifest: Path) -> int:
    hashes = collect_hashes(target, excluded=manifest)
    payload: dict[str, Any] = {
        "version": MANIFEST_VERSION,
        "algorithm": "sha256",
        "files": hashes,
    }

    manifest.parent.mkdir(parents=True, exist_ok=True)
    manifest.write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(f"[+] Baseline saved: {manifest}")
    print(f"[+] Files recorded: {len(hashes)}")
    return 0


def check_baseline(target: Path, manifest: Path) -> int:
    if not manifest.is_file():
        print(f"[!] Manifest not found: {manifest}", file=sys.stderr)
        return 2

    try:
        payload = json.loads(manifest.read_text(encoding="utf-8"))
        if payload.get("version") != MANIFEST_VERSION:
            raise ValueError("Unsupported manifest version.")
        if payload.get("algorithm") != "sha256":
            raise ValueError("Unsupported hash algorithm.")
        expected = payload["files"]
        if not isinstance(expected, dict):
            raise ValueError("Manifest 'files' field must be an object.")
    except (OSError, json.JSONDecodeError, KeyError, ValueError) as error:
        print(f"[!] Invalid manifest: {error}", file=sys.stderr)
        return 2

    current = collect_hashes(target, excluded=manifest)
    expected_names = set(expected)
    current_names = set(current)

    added = sorted(current_names - expected_names)
    missing = sorted(expected_names - current_names)
    changed = sorted(
        name for name in expected_names & current_names
        if expected[name] != current[name]
    )

    if not (added or missing or changed):
        print("[OK] No file changes detected.")
        print(f"[OK] Checked {len(current)} file(s).")
        return 0

    print("[!] File changes detected:")
    for name in added:
        print(f"  [ADDED]    {name}")
    for name in changed:
        print(f"  [MODIFIED] {name}")
    for name in missing:
        print(f"  [MISSING]  {name}")

    print(
        f"\nSummary: {len(added)} added, "
        f"{len(changed)} modified, {len(missing)} missing."
    )
    return 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Defensive file-integrity checker using SHA-256."
    )
    commands = parser.add_subparsers(dest="command", required=True)

    baseline_parser = commands.add_parser(
        "baseline", help="Create a trusted baseline for a file or directory."
    )
    baseline_parser.add_argument("target", type=Path, help="File or directory to monitor.")
    baseline_parser.add_argument(
        "-m", "--manifest", type=Path, default=Path("integrity-baseline.json"),
        help="Output manifest path (default: integrity-baseline.json).",
    )

    check_parser = commands.add_parser(
        "check", help="Compare current files with a saved baseline."
    )
    check_parser.add_argument("target", type=Path, help="File or directory to check.")
    check_parser.add_argument(
        "-m", "--manifest", type=Path, default=Path("integrity-baseline.json"),
        help="Baseline manifest path (default: integrity-baseline.json).",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    try:
        if args.command == "baseline":
            return save_baseline(args.target, args.manifest)
        return check_baseline(args.target, args.manifest)
    except (OSError, ValueError) as error:
        print(f"[!] Error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
