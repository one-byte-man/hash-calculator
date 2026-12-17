# HashCalc (`hashcalc`)

Cross-platform Python CLI and interactive **Rich** TUI toolkit for computing, verifying, and comparing cryptographic file and text hashes (MD5, SHA-1, SHA-256, SHA-512).

> **Note:** Cryptographic hashes are one-way digests used for integrity verification and file comparison—not encryption. For security-critical verification, prefer **SHA-256** or **SHA-512** over legacy algorithms like MD5 or SHA-1.

## Requirements & Compatibility

- **Python Version:** Python **3.10 or higher**
- **Supported Operating Systems:**
  - **Windows** (Windows 10 / 11 — PowerShell, CMD, Windows Terminal)
  - **Linux** (Ubuntu, Debian, Fedora, Arch, Kali, etc.)
  - **macOS** (Intel & Apple Silicon)
- **Dependencies:**
  - `rich >= 13.0.0` (interactive terminal UI, tables, and colored output)
  - `pytest` (optional, for running the unit test suite)
- **Encoding Standard:** Full UTF-8 support for text hashing (including multi-byte Unicode and Turkish characters).

## Features

- **Multiple Hash Algorithms:** Supports `md5`, `sha1`, `sha256`, and `sha512`.
- **File & Text Hashing:** Compute hashes for any UTF-8 text string or binary file safely using chunked streaming (low memory usage even for large files).
- **Hash Verification:** Compare a file or text directly against an expected hash digest (case-insensitive matching).
- **File Comparison:** Quickly verify whether two files are identical by comparing their digests.
- **Dual Mode:** Pipe-friendly CLI subcommands (`stdout` clean, errors to `stderr`) + interactive Rich TUI when launched without arguments.

## Project Structure

```text
hashcalc/
├── pyproject.toml          # Packaging, dependencies, and 'hashcalc' entry point
├── .gitignore
├── README.md
├── LICENSE                 # MIT License
├── hashcalc/
│   ├── __init__.py         # Package metadata and version
│   ├── core.py             # Pure Python hashing, streaming, and verification engine
│   ├── cli.py              # argparse subcommands and TUI launcher
│   └── tui.py              # Rich interactive terminal interface
└── tests/
    └── test_core.py        # Pytest unit tests
```

## Installation

```bash
git clone https://github.com/one-byte-man/hashcalc.git
cd hashcalc

# Create and activate a virtual environment
python -m venv .venv

# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1

# Linux / macOS
# source .venv/bin/activate

# Install in editable mode
python -m pip install -e .
```

## Usage

### Interactive TUI

Run with no arguments to open the interactive menu:

```bash
hashcalc
```

_(Tip: On Windows, you can drag and drop files directly into the terminal prompt—surrounding quotes are automatically stripped.)_

### CLI Examples

```bash
# Check version
hashcalc --version

# Hash a text string
hashcalc text "Merhaba Dünya!" -a sha256

# Hash a file
hashcalc file sample.bin -a sha256

# Verify a file against an expected hash
hashcalc verify sample.bin <expected_hash> -a sha256

# Compare two files
hashcalc compare file1.bin file2.bin -a sha256
```

### Exit Codes

| Code | Meaning                                                        |
| ---- | -------------------------------------------------------------- |
| `0`  | Success (or hash match)                                        |
| `1`  | Verification / comparison mismatch                             |
| `2`  | Error (invalid algorithm, file not found, or permission error) |

## Running Tests

```bash
python -m pip install pytest
pytest -v
```

## Security Notes

- **Legacy Algorithms:** `MD5` and `SHA-1` are cryptographically weak and vulnerable to collision attacks. They are included for compatibility and learning purposes only; prefer `SHA-256`, `SHA-512`, `SHA-3`, or `BLAKE2` for security-critical verification.
- **Integrity vs. Authenticity:** A matching hash confirms that the file content matches the expected digest, **not** that the source is trustworthy (use digital signatures for authenticity).
- **Privacy:** No file contents or hashes are logged or stored on disk unless you explicitly export directory scan results using `-o` / `--output`.

## License

MIT License — Ahmet Akpınar
