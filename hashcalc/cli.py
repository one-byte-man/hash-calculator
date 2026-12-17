import argparse
import sys

from hashcalc.core import (
    SUPPORTED_ALGORITHMS,
    compare_hashes,
    export_results,
    hash_directory,
    hash_file,
    hash_text,
    is_legacy_algorithm,
)
from hashcalc.tui import run_tui


def _warn_if_legacy(algorithm: str) -> None:
    """Print a security warning to stderr if a legacy algorithm is selected."""
    if is_legacy_algorithm(algorithm):
        print(
            f"[WARNING] '{algorithm.upper()}' is cryptographically weak and not "
            "recommended for security-critical integrity verification.",
            file=sys.stderr,
        )


def build_parser() -> argparse.ArgumentParser:
    """Create and configure the command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog="hashcalc",
        description=(
            "Calculate and compare cryptographic hashes for text, files, and directories. "
            "Run without arguments to launch the interactive TUI."
        ),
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

    # Subcommand: dir
    dir_parser = subparsers.add_parser(
        "dir", help="Compute hashes for all files in a directory."
    )
    dir_parser.add_argument("path", help="Path to the directory.")
    dir_parser.add_argument(
        "-a",
        "--algo",
        default="sha256",
        choices=SUPPORTED_ALGORITHMS,
        help="Hash algorithm to use (default: sha256).",
    )
    dir_parser.add_argument(
        "--no-recursive",
        action="store_true",
        help="Do not scan subdirectories.",
    )
    dir_parser.add_argument(
        "-o",
        "--output",
        help="Optional output file path to export results.",
    )
    dir_parser.add_argument(
        "-f",
        "--format",
        choices=["json", "csv", "txt"],
        default="json",
        help="Export format when using --output (default: json).",
    )

    # Subcommand: match
    match_parser = subparsers.add_parser(
        "match", help="Compare two hash strings directly."
    )
    match_parser.add_argument("hash_a", help="First hash string.")
    match_parser.add_argument("hash_b", help="Second hash string.")

    return parser


def main() -> int:
    # Launch interactive TUI when invoked with no CLI arguments
    if len(sys.argv) == 1:
        run_tui()
        return 0

    parser = build_parser()
    args = parser.parse_args()

    try:
        if args.command != "match":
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
            print(f"{args.file_a}: {digest_a}")
            print(f"{args.file_b}: {digest_b}")
            if matched:
                print("[MATCH] Both files are identical.")
                return 0
            print("[MISMATCH] The files are different.")
            return 1

        elif args.command == "dir":
            results = hash_directory(args.path, args.algo, recursive=not args.no_recursive)
            if args.output:
                saved = export_results(results, args.output, fmt=args.format)
                print(f"Exported {len(results)} file hash(es) to {saved}")
            else:
                for item in results:
                    print(f"{item['hash']}  {item['path']}")

        elif args.command == "match":
            if compare_hashes(args.hash_a, args.hash_b):
                print("[MATCH] Both hash values are identical.")
                return 0
            print(f"[MISMATCH] Hash A: {args.hash_a.strip().lower()}")
            print(f"[MISMATCH] Hash B: {args.hash_b.strip().lower()}")
            return 1

        return 0

    except (FileNotFoundError, PermissionError, ValueError) as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
