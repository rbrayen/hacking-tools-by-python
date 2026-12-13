# File Integrity Checker

A beginner-friendly defensive tool that records SHA-256 hashes and later reports files that were added, modified, or removed.

## Requirements

- Python 3.10 or newer
- No third-party packages

## Use it

Create a baseline for a directory you own or administer:

```bash
python3 tools/file_integrity.py baseline ./my-folder --manifest ./integrity-baseline.json
```

Check the directory later:

```bash
python3 tools/file_integrity.py check ./my-folder --manifest ./integrity-baseline.json
```

You can also monitor one file:

```bash
python3 tools/file_integrity.py baseline ./important.conf --manifest ./important-baseline.json
python3 tools/file_integrity.py check ./important.conf --manifest ./important-baseline.json
```

## Exit codes

- `0`: baseline created, or no changes found
- `1`: changes found
- `2`: invalid arguments, missing files, or invalid manifest

## Important notes

- Create the baseline when you trust the files. If a file is already altered, that altered version becomes the baseline.
- Keep the manifest somewhere separate from the directory being monitored. Protect it from unauthorized changes.
- A hash detects a difference; it does not explain whether the change is malicious.
- Only use this on files you own or are authorized to monitor.

## What you learn

- `hashlib.sha256()`: creates a cryptographic hash.
- Binary file reading: works for text and non-text files.
- `pathlib`: safely handles file and directory paths.
- JSON: stores the baseline in a readable format.
- Set comparison: identifies added and missing files.
