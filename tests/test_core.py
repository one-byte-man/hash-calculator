import pytest

from hashcalc.core import (
    SUPPORTED_ALGORITHMS,
    compare_hashes,
    hash_file,
    hash_text,
    is_legacy_algorithm,
)


def test_hash_text_sha256_known_vector():
    expected = "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824"
    assert hash_text("hello", "sha256") == expected


def test_hash_text_all_supported_algorithms():
    for algo in SUPPORTED_ALGORITHMS:
        digest = hash_text("test", algo)
        assert isinstance(digest, str)
        assert len(digest) > 0


def test_hash_text_unsupported_algorithm():
    with pytest.raises(ValueError, match="Unsupported algorithm"):
        hash_text("hello", "unknown_algo")


def test_is_legacy_algorithm():
    assert is_legacy_algorithm("md5") is True
    assert is_legacy_algorithm("SHA1") is True
    assert is_legacy_algorithm("sha256") is False
    assert is_legacy_algorithm("blake2b") is False


def test_hash_file_matches_text_hash(tmp_path):
    sample_file = tmp_path / "sample.txt"
    sample_file.write_text("hello world", encoding="utf-8")

    expected = hash_text("hello world", "sha256")
    assert hash_file(sample_file, "sha256") == expected


def test_hash_file_chunked_reading(tmp_path):
    sample_file = tmp_path / "large.bin"
    content = b"A" * 1000
    sample_file.write_bytes(content)

    digest_chunked = hash_file(sample_file, "sha256", chunk_size=16)
    digest_default = hash_file(sample_file, "sha256")
    assert digest_chunked == digest_default


def test_hash_file_not_found(tmp_path):
    missing = tmp_path / "does_not_exist.txt"
    with pytest.raises(FileNotFoundError):
        hash_file(missing, "sha256")


def test_hash_file_on_directory(tmp_path):
    with pytest.raises(ValueError, match="Path is not a file"):
        hash_file(tmp_path, "sha256")


def test_compare_hashes_normalization():
    h1 = "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824"
    h2 = "  2CF24DBA5FB0A30E26E83B2AC5B9E29E1B161E5C1FA7425E73043362938B9824\n"
    h3 = "0000000000000000000000000000000000000000000000000000000000000000"

    assert compare_hashes(h1, h2) is True
    assert compare_hashes(h1, h3) is False
