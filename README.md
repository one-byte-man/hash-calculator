# Hash Calculator (CLI)

A lightweight, cross-platform, zero-dependency Python command-line tool for calculating and verifying cryptographic hashes of text strings and files. Works seamlessly on both **Windows (PowerShell)** and **Linux (Bash/Shell)**.

## Features

- **Supported Algorithms:** `md5`, `sha1`, `sha256`, `sha512`, `sha3_256`, `sha3_512`, `blake2b`, `blake2s`.
- **Memory-Efficient File Hashing:** Reads large files in 64 KB chunks to prevent high RAM usage.
- **Clean, Pipe-Friendly Output:** Outputs raw hash digests to `stdout`, making redirection (`> hash.txt`) and scripting easy.
- **Security Warnings:** Prints a warning to `stderr` when legacy algorithms (`md5`, `sha1`) are used, without polluting the hash output.
- **Normalization on Compare:** Ignores case differences and leading/trailing whitespace when verifying or comparing hashes.
- **Tested:** Includes unit tests with `pytest`.

## Requirements

- Python 3.10+ (uses only the Python standard library)
- `pytest` (optional, for running tests)

## Usage

Run commands from the project root directory using `python -m hashcalc.cli`:

### 1. Hash a text string

```bash
python -m hashcalc.cli text "hello world"
python -m hashcalc.cli text "hello world" -a blake2b
```

### 2. Hash a file

```bash
python -m hashcalc.cli file path/to/file.zip
python -m hashcalc.cli file path/to/file.zip --algo sha512
```

### 3. Save output to a file

```bash
python -m hashcalc.cli file path/to/file.zip > file.sha256
```

### 4. Verify a file against an expected hash

```bash
python -m hashcalc.cli verify path/to/file.zip <expected_hash> -a sha256
```

### 5. Compare two files

```bash
python -m hashcalc.cli compare file_a.bin file_b.bin -a sha256
```

## Exit Codes

| Code | Meaning                                                     |
| ---- | ----------------------------------------------------------- |
| `0`  | Success / Hashes match                                      |
| `1`  | Hashes do not match                                         |
| `2`  | Error (file not found, permission denied, or invalid input) |

## Running Tests

```bash
python -m pytest -v
```

## Security Notes

- **Legacy Algorithms:** `MD5` and `SHA-1` are cryptographically weak and vulnerable to collision attacks. They are included for compatibility and learning purposes only; prefer `SHA-256`, `SHA-512`, `SHA-3`, or `BLAKE2` for security-critical verification.
- **Integrity vs. Authenticity:** A matching hash confirms that the file content matches the expected digest, **not** that the source is trustworthy (for that, a digital signature is required).
- **Privacy:** No file contents or hashes are logged or stored on disk by the tool.

## Roadmap

- [x] v1.0: Cross-platform CLI (`text`, `file`, `verify`, `compare`) with unit tests
- [ ] v2.0: Interactive Terminal User Interface (TUI)
