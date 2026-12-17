import csv
import json

import pytest

from hashcalc.core import (
    SUPPORTED_ALGORITHMS,
    compare_hashes,
    export_results,
    hash_directory,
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


def test_hash_file_progress_callback(tmp_path):
    sample_file = tmp_path / "progress.bin"
    sample_file.write_bytes(b"B" * 100)

    calls: list[tuple[int, int]] = []
    hash_file(sample_file, "sha256", chunk_size=30, progress_callback=lambda r, t: calls.append((r, t)))

    assert len(calls) > 0
    assert calls[-1] == (100, 100)


def test_hash_file_not_found(tmp_path):
    missing = tmp_path / "does_not_exist.txt"
    with pytest.raises(FileNotFoundError):
        hash_file(missing, "sha256")


def test_hash_file_on_directory(tmp_path):
    with pytest.raises(ValueError, match="Path is not a file"):
        hash_file(tmp_path, "sha256")


def test_hash_directory_recursive_and_non_recursive(tmp_path):
    (tmp_path / "a.txt").write_text("alpha", encoding="utf-8")
    sub = tmp_path / "sub"
    sub.mkdir()
    (sub / "b.txt").write_text("beta", encoding="utf-8")

    rec_results = hash_directory(tmp_path, "sha256", recursive=True)
    non_rec_results = hash_directory(tmp_path, "sha256", recursive=False)

    assert len(rec_results) == 2
    assert len(non_rec_results) == 1
    assert rec_results[0]["algorithm"] == "sha256"

def test_export_results_csv_formula_injection_with_leading_space(tmp_path):
    sample_results = [
        {
            "path": " =cmd|' /C calc'!A0", 
            "algorithm": "sha256",
            "size_bytes": 12,
            "hash": "abc123",
        }
    ]
    csv_out = export_results(sample_results, tmp_path / "out.csv", fmt="csv")
    with csv_out.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert rows[0]["path"].startswith("'")

def test_export_results_empty_txt(tmp_path):
    out = export_results([], tmp_path / "empty.txt", fmt="txt")
    assert out.read_text(encoding="utf-8") == ""

def test_export_results_json_csv_txt(tmp_path):
    sample_results = [
        {
            "path": "=cmd|' /C calc'!A0",
            "algorithm": "sha256",
            "size_bytes": 12,
            "hash": "abc123",
        }
    ]

    json_out = export_results(sample_results, tmp_path / "out.json", fmt="json")
    loaded = json.loads(json_out.read_text(encoding="utf-8"))
    assert loaded == sample_results

    csv_out = export_results(sample_results, tmp_path / "out.csv", fmt="csv")
    with csv_out.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert rows[0]["path"].startswith("'=")

    txt_out = export_results(sample_results, tmp_path / "out.txt", fmt="txt")
    assert txt_out.read_text(encoding="utf-8").strip() == "abc123  =cmd|' /C calc'!A0"


def test_export_results_invalid_format(tmp_path):
    with pytest.raises(ValueError, match="Unsupported export format"):
        export_results([], tmp_path / "out.xml", fmt="xml")


def test_compare_hashes_normalization():
    h1 = "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824"
    h2 = "  2CF24DBA5FB0A30E26E83B2AC5B9E29E1B161E5C1FA7425E73043362938B9824\n"
    h3 = "0000000000000000000000000000000000000000000000000000000000000000"

    assert compare_hashes(h1, h2) is True
    assert compare_hashes(h1, h3) is False
