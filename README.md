# Hash Calculator (CLI & Interactive TUI)

A lightweight, cross-platform Python tool for calculating, verifying, and comparing cryptographic hashes of text strings, files, and directories. Designed to work natively on both **Windows (PowerShell)** and **Linux (Bash/Shell)** via a clean CLI or a `rich`-powered interactive terminal interface.

## Features

- **Dual Mode (CLI & TUI):** Run with arguments for fast scripting/piping, or run `hashcalc` with no arguments to launch the interactive menu.
- **Supported Algorithms:** `md5`, `sha1`, `sha256`, `sha512`, `sha3_256`, `sha3_512`, `blake2b`, `blake2s`.
- **Memory-Efficient File Hashing:** Reads large files in 64 KB chunks to prevent high RAM usage, with a live progress bar in TUI mode.
- **Directory Scanning & Export:** Recursively scan directories and export results to **JSON**, **CSV**, or **TXT** (`sha256sum`-compatible format).
- **Direct Hash & File Comparison:** Verify files against expected digests (`verify`), compare two files (`compare`), or compare two raw hash strings (`match`) with case/whitespace normalization.
- **Security-First Design:**
  - Uses constant-time comparison (`hmac.compare_digest`) when verifying or matching hashes.
  - Neutralizes CSV formula injection when exporting results to spreadsheets.
  - Skips symlinks and gracefully handles unreadable files (`PermissionError`) during directory scans.
  - Prints warnings to `stderr` when legacy algorithms (`md5`, `sha1`) are used without polluting raw `stdout` output.
- **Tested:** Comprehensive unit tests included via `pytest`.

## Requirements

- Python 3.10+
- `rich` (installed automatically via `pyproject.toml`)
- `pytest` (optional, for running tests)

## Installation

### Install directly from GitHub

```bash
pip install git+[https://github.com/YOUR_USERNAME/hash-calculator.git](https://github.com/YOUR_USERNAME/hash-calculator.git)
```

### Install locally (for development)

```bash
git clone [https://github.com/YOUR_USERNAME/hash-calculator.git](https://github.com/YOUR_USERNAME/hash-calculator.git)
cd hash-calculator
pip install -e .
```

After installation, the `hashcalc` command is available globally from any directory.

## Usage

### Interactive TUI Mode

Simply run without arguments:

```bash
hashcalc
```

### CLI Commands

#### 1. Hash a text string

```bash
hashcalc text "hello world"
hashcalc text "hello world" -a blake2b
```

#### 2. Hash a file

```bash
hashcalc file path/to/file.zip
hashcalc file path/to/file.zip --algo sha512
hashcalc file path/to/file.zip > file.sha256
```

#### 3. Verify a file against an expected hash

```bash
hashcalc verify path/to/file.zip <expected_hash> -a sha256
```

#### 4. Compare two files

```bash
hashcalc compare file_a.bin file_b.bin -a sha256
```

#### 5. Compare two hash strings directly

```bash
hashcalc match <hash_a> <hash_b>
```

#### 6. Scan a directory (with optional export)

```bash
# Print results to terminal
hashcalc dir path/to/folder -a sha256

# Scan without subdirectories
hashcalc dir path/to/folder --no-recursive

# Export results to JSON, CSV, or TXT
hashcalc dir path/to/folder -o results.json -f json
hashcalc dir path/to/folder -o results.csv -f csv
hashcalc dir path/to/folder -o checksums.txt -f txt
```

## Exit Codes

| Code | Meaning                                                            |
| ---- | ------------------------------------------------------------------ |
| `0`  | Success / Hashes match                                             |
| `1`  | Hashes do not match                                                |
| `2`  | Error (file/directory not found, permission denied, invalid input) |

## Running Tests

```bash
python -m pytest -v
```

## Security Notes

- **Legacy Algorithms:** `MD5` and `SHA-1` are cryptographically weak and vulnerable to collision attacks. They are included for compatibility and learning purposes only; prefer `SHA-256`, `SHA-512`, `SHA-3`, or `BLAKE2` for security-critical verification.
- **Integrity vs. Authenticity:** A matching hash confirms that the file content matches the expected digest, **not** that the source is trustworthy (use digital signatures for authenticity).
- **Privacy:** No file contents or hashes are logged or stored on disk unless you explicitly export directory scan results using `-o` / `--output`.

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
