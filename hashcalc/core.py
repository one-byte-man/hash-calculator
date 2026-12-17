import hashlib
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


def _get_hasher(algorithm: str):
    algo = algorithm.strip().lower()
    if algo not in SUPPORTED_ALGORITHMS:
        supported = ", ".join(SUPPORTED_ALGORITHMS)
        raise ValueError(f"Unsupported algorithm: '{algorithm}'. Supported algorithms: {supported}")
    return hashlib.new(algo)


def is_legacy_algorithm(algorithm: str) -> bool:
    return algorithm.strip().lower() in LEGACY_ALGORITHMS


def hash_text(text: str, algorithm: str = "sha256") -> str:
    hasher = _get_hasher(algorithm)
    hasher.update(text.encode("utf-8"))
    return hasher.hexdigest()


def hash_file(file_path: str | Path, algorithm: str = "sha256", chunk_size: int = 65536) -> str:
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    if not path.is_file():
        raise ValueError(f"Path is not a file: {path}")

    hasher = _get_hasher(algorithm)
    with path.open("rb") as f:
        while chunk := f.read(chunk_size):
            hasher.update(chunk)

    return hasher.hexdigest()


def compare_hashes(hash_a: str, hash_b: str) -> bool:
    return hash_a.strip().lower() == hash_b.strip().lower()
