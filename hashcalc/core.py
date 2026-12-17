import csv
import hashlib
import hmac
import json
from collections.abc import Callable
from pathlib import Path

SUPPORTED_ALGORITHMS = (
    "md5",
    "sha1",
    "sha256",
    "sha512",
    "sha3_256",
    "sha3_512",
    "blake2b",
    "blake2s",
)

LEGACY_ALGORITHMS = {"md5", "sha1"}
_CSV_FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r", " ")


def _get_hasher(algorithm: str):
    """Return the appropriate hashlib object for the given algorithm name."""
    algo = algorithm.strip().lower()
    if algo not in SUPPORTED_ALGORITHMS:
        supported = ", ".join(SUPPORTED_ALGORITHMS)
        raise ValueError(f"Unsupported algorithm: '{algorithm}'. Supported algorithms: {supported}")
    return hashlib.new(algo)


def _sanitize_csv_cell(value: str) -> str:
    """Prevent CSV formula injection in spreadsheet applications like Excel."""
    if value.lstrip().startswith(_CSV_FORMULA_PREFIXES):
        return f"'{value}"
    return value


def is_legacy_algorithm(algorithm: str) -> bool:
    """Return True if the algorithm is considered cryptographically weak/legacy."""
    return algorithm.strip().lower() in LEGACY_ALGORITHMS


def hash_text(text: str, algorithm: str = "sha256") -> str:
    """Compute the hash digest of a text string using the specified algorithm."""
    hasher = _get_hasher(algorithm)
    hasher.update(text.encode("utf-8"))
    return hasher.hexdigest()


def hash_file(
    file_path: str | Path,
    algorithm: str = "sha256",
    chunk_size: int = 65536,
    progress_callback: Callable[[int, int], None] | None = None,
) -> str:
    if chunk_size <= 0:
        raise ValueError(f"chunk_size must be positive, got {chunk_size}")
    ...
    """Compute the hash digest of a file using memory-efficient chunked reading.

    If progress_callback is provided, it is called with (bytes_read, total_bytes).
    """
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    if not path.is_file():
        raise ValueError(f"Path is not a file: {path}")

    total_size = path.stat().st_size
    bytes_read = 0
    hasher = _get_hasher(algorithm)

    with path.open("rb") as f:
        while chunk := f.read(chunk_size):
            hasher.update(chunk)
            bytes_read += len(chunk)
            if progress_callback is not None:
                progress_callback(bytes_read, total_size)

    return hasher.hexdigest()


def hash_directory(
    dir_path: str | Path,
    algorithm: str = "sha256",
    recursive: bool = True,
) -> list[dict[str, str | int]]:
    """Compute hashes for all regular files in a directory, skipping symlinks and unreadable files."""
    directory = Path(dir_path)

    if not directory.exists():
        raise FileNotFoundError(f"Directory not found: {directory}")
    if not directory.is_dir():
        raise ValueError(f"Path is not a directory: {directory}")

    pattern = "**/*" if recursive else "*"
    files = sorted(
        (p for p in directory.glob(pattern)
        if not p.is_symlink() and p.is_file()),
        key=lambda p: str(p),
    )

    results: list[dict[str, str | int]] = []
    for file_path in files:
        try:
            digest = hash_file(file_path, algorithm)
            size_bytes = file_path.stat().st_size
        except (PermissionError, OSError):
            continue

        results.append(
            {
                "path": str(file_path),
                "algorithm": algorithm.strip().lower(),
                "size_bytes": size_bytes,
                "hash": digest,
            }
        )

    return results


def export_results(
    results: list[dict[str, str | int]],
    output_path: str | Path,
    fmt: str = "json",
) -> Path:
    """Export directory hash results to JSON, CSV, or TXT format."""
    out = Path(output_path)
    export_format = fmt.strip().lower()

    if export_format == "json":
        out.write_text(json.dumps(results, indent=2), encoding="utf-8")
    elif export_format == "csv":
        with out.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["path", "algorithm", "size_bytes", "hash"])
            writer.writeheader()
            for row in results:
                sanitized_row = {
                    k: _sanitize_csv_cell(str(v))
                    for k, v in row.items()
                }
                writer.writerow(sanitized_row)
    elif export_format == "txt":
        lines = [f"{item['hash']}  {item['path']}" for item in results]
        content = "\n".join(lines) + "\n" if lines else ""
        out.write_text(content, encoding="utf-8")
    else:
        raise ValueError(f"Unsupported export format: '{fmt}'. Use json, csv, or txt.")

    return out


def compare_hashes(hash_a: str, hash_b: str) -> bool:
    """Compare two hash strings in constant time, ignoring whitespace and case."""
    a = hash_a.strip().lower().encode("utf-8")
    b = hash_b.strip().lower().encode("utf-8")
    return hmac.compare_digest(a, b)
