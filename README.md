# Hacking Tools by Python

A collection of Python utilities for learning networking and defensive security.

## Defensive tools

### File Integrity Checker

Records SHA-256 hashes and detects files that were added, modified, or removed.

```bash
python3 tools/file_integrity.py --help
python3 tools/file_integrity.py baseline ./folder --manifest ./baseline.json
python3 tools/file_integrity.py check ./folder --manifest ./baseline.json
```

See [the beginner guide](docs/file-integrity.md) for examples and explanations.

## Responsible use

Use these tools only on systems, networks, and files you own or have explicit permission to assess.
