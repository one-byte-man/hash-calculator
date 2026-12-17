import argparse
import sys

from hashcalc.core import (
    SUPPORTED_ALGORITHMS,
    compare_hashes,
    hash_file,
    hash_text,
    is_legacy_algorithm,
)


def _warn_if_legacy(algorithm: str) -> None:
    if is_legacy_algorithm(algorithm):
        print(
            f"[WARNING] '{algorithm.upper()}' is cryptographically weak and not "
            "recommended for security-critical integrity verification.",
            file=sys.stderr,
        )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="hashcalc",
        description="Calculate and compare cryptographic hashes for text and files.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Subcommand: text
    text_parser = subparsers.add_parser("text", help="Compute the hash of a text string.")
    text_parser.add_argument("value", help="Text string to hash.")
    text_parser.add_argument(
        "-a",
        "--algo",
        default="sha256",
        choices=SUPPORTED_ALGORITHMS,
        help="Hash algorithm to use (default: sha256).",
    )

    # Subcommand: file
    file_parser = subparsers.add_parser("file", help="Compute the hash of a file.")
    file_parser.add_argument("path", help="Path to the file.")
    file_parser.add_argument(
        "-a",
        "--algo",
        default="sha256",
        choices=SUPPORTED_ALGORITHMS,
        help="Hash algorithm to use (default: sha256).",
    )

    # Subcommand: verify
    verify_parser = subparsers.add_parser(
        "verify", help="Verify a file against an expected hash value."
    )
    verify_parser.add_argument("path", help="Path to the file.")
    verify_parser.add_argument("expected", help="Expected hash value.")
    verify_parser.add_argument(
        "-a",
        "--algo",
        default="sha256",
        choices=SUPPORTED_ALGORITHMS,
        help="Hash algorithm to use (default: sha256).",
    )

    # Subcommand: compare
    compare_parser = subparsers.add_parser(
        "compare", help="Compare two files using their hash values."
    )
    compare_parser.add_argument("file_a", help="Path to the first file.")
    compare_parser.add_argument("file_b", help="Path to the second file.")
    compare_parser.add_argument(
        "-a",
        "--algo",
        default="sha256",
        choices=SUPPORTED_ALGORITHMS,
        help="Hash algorithm to use (default: sha256).",
    )

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    try:
        _warn_if_legacy(args.algo)

        if args.command == "text":
            digest = hash_text(args.value, args.algo)
            print(digest)

        elif args.command == "file":
            digest = hash_file(args.path, args.algo)
            print(digest)

        elif args.command == "verify":
            actual = hash_file(args.path, args.algo)
            matched = compare_hashes(actual, args.expected)
            if matched:
                print(f"[MATCH] The {args.algo.upper()} hash matches.")
                return 0
            print(f"[MISMATCH] Expected: {args.expected.strip().lower()}")
            print(f"[MISMATCH] Actual:   {actual}")
            return 1

        elif args.command == "compare":
            digest_a = hash_file(args.file_a, args.algo)
            digest_b = hash_file(args.file_b, args.algo)
            matched = compare_hashes(digest_a, digest_b)
            print(f"{args.algo.upper()} ({args.file_a}): {digest_a}")
            print(f"{args.algo.upper()} ({args.file_b}): {digest_b}")
            if matched:
                print("[MATCH] Both files are identical.")
                return 0
            print("[MISMATCH] The files are different.")
            return 1

        return 0

    except (FileNotFoundError, PermissionError, ValueError) as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
