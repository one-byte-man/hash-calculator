from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.progress import BarColumn, Progress, TextColumn, TransferSpeedColumn
from rich.prompt import Confirm, Prompt
from rich.table import Table

from hashcalc.core import (
    SUPPORTED_ALGORITHMS,
    compare_hashes,
    export_results,
    hash_directory,
    hash_file,
    hash_text,
    is_legacy_algorithm,
)

console = Console()


def _select_algorithm() -> str:
    """Prompt the user to pick a hash algorithm."""
    algo = Prompt.ask(
        "[bold cyan]Select algorithm[/bold cyan]",
        choices=list(SUPPORTED_ALGORITHMS),
        default="sha256",
    )
    if is_legacy_algorithm(algo):
        console.print(
            f"[bold yellow][WARNING][/bold yellow] '{algo.upper()}' is cryptographically weak "
            "and not recommended for security-critical verification."
        )
    return algo


def _hash_file_with_progress(file_path: str, algorithm: str) -> str:
    """Compute a file's hash while displaying a rich progress bar."""
    path = Path(file_path)
    total_size = path.stat().st_size if path.exists() and path.is_file() else 0

    with Progress(
        TextColumn("[bold blue]{task.description}"),
        BarColumn(),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        TransferSpeedColumn(),
        console=console,
        transient=True,
    ) as progress:
        task = progress.add_task(f"Hashing {path.name}", total=total_size or 1)

        def on_progress(bytes_read: int, _total: int) -> None:
            progress.update(task, completed=bytes_read)

        return hash_file(path, algorithm, progress_callback=on_progress)


def _handle_text() -> None:
    text = Prompt.ask("[bold cyan]Enter text to hash[/bold cyan]")
    algo = _select_algorithm()
    digest = hash_text(text, algo)
    console.print(Panel(digest, title=f"{algo.upper()} Digest", border_style="green"))


def _handle_file() -> None:
    file_path = Prompt.ask("[bold cyan]Enter file path[/bold cyan]").strip('"')
    algo = _select_algorithm()
    digest = _hash_file_with_progress(file_path, algo)
    console.print(Panel(digest, title=f"{algo.upper()} ({file_path})", border_style="green"))


def _handle_verify() -> None:
    file_path = Prompt.ask("[bold cyan]Enter file path[/bold cyan]").strip('"')
    expected = Prompt.ask("[bold cyan]Enter expected hash[/bold cyan]")
    algo = _select_algorithm()
    actual = _hash_file_with_progress(file_path, algo)

    if compare_hashes(actual, expected):
        console.print(Panel(f"[bold green]MATCH[/bold green]\n{actual}", title="Verification"))
    else:
        console.print(
            Panel(
                f"[bold red]MISMATCH[/bold red]\n"
                f"Expected: {expected.strip().lower()}\n"
                f"Actual:   {actual}",
                title="Verification",
                border_style="red",
            )
        )


def _handle_compare() -> None:
    file_a = Prompt.ask("[bold cyan]Enter first file path[/bold cyan]").strip('"')
    file_b = Prompt.ask("[bold cyan]Enter second file path[/bold cyan]").strip('"')
    algo = _select_algorithm()

    digest_a = _hash_file_with_progress(file_a, algo)
    digest_b = _hash_file_with_progress(file_b, algo)

    table = Table(title=f"Comparison ({algo.upper()})")
    table.add_column("File", style="cyan")
    table.add_column("Hash", style="white")
    table.add_row(file_a, digest_a)
    table.add_row(file_b, digest_b)
    console.print(table)

    if compare_hashes(digest_a, digest_b):
        console.print("[bold green][MATCH] Both files are identical.[/bold green]")
    else:
        console.print("[bold red][MISMATCH] The files are different.[/bold red]")


def _handle_directory() -> None:
    dir_path = Prompt.ask("[bold cyan]Enter directory path[/bold cyan]").strip('"')
    algo = _select_algorithm()
    recursive = Confirm.ask("[bold cyan]Include subdirectories?[/bold cyan]", default=True)

    results = hash_directory(dir_path, algo, recursive=recursive)
    if not results:
        console.print("[yellow]No files found in the specified directory.[/yellow]")
        return

    table = Table(title=f"Directory Hashes ({algo.upper()}) - {len(results)} file(s)")
    table.add_column("File", style="cyan")
    table.add_column("Size (B)", justify="right", style="magenta")
    table.add_column("Hash", style="white")

    for item in results:
        table.add_row(str(item["path"]), str(item["size_bytes"]), str(item["hash"]))

    console.print(table)

    if Confirm.ask("[bold cyan]Export results to a file?[/bold cyan]", default=False):
        fmt = Prompt.ask(
            "[bold cyan]Export format[/bold cyan]",
            choices=["json", "csv", "txt"],
            default="json",
        )
        out_path = Prompt.ask(
            "[bold cyan]Output file path[/bold cyan]",
            default=f"hashes.{fmt}",
        ).strip('"')
        saved = export_results(results, out_path, fmt=fmt)
        console.print(f"[bold green]Exported successfully to:[/bold green] {saved}")


def _handle_match() -> None:
    hash_a = Prompt.ask("[bold cyan]Enter first hash[/bold cyan]")
    hash_b = Prompt.ask("[bold cyan]Enter second hash[/bold cyan]")

    if compare_hashes(hash_a, hash_b):
        console.print(
            Panel("[bold green]MATCH[/bold green]\nBoth hash values are identical.", title="Hash Comparison")
        )
    else:
        console.print(
            Panel(
                f"[bold red]MISMATCH[/bold red]\n"
                f"Hash A: {hash_a.strip().lower()}\n"
                f"Hash B: {hash_b.strip().lower()}",
                title="Hash Comparison",
                border_style="red",
            )
        )


def run_tui() -> None:
    """Launch the interactive Rich terminal user interface."""
    console.print(
        Panel(
            "[bold white]Hash Calculator v2.0[/bold white]\n"
            "[dim]Cross-platform CLI & Interactive TUI Tool[/dim]",
            border_style="cyan",
        )
    )

    while True:
        console.print(
            "\n[bold]Choose an action:[/bold]\n"
            "  [cyan]1[/cyan]. Hash text\n"
            "  [cyan]2[/cyan]. Hash a file\n"
            "  [cyan]3[/cyan]. Verify a file against an expected hash\n"
            "  [cyan]4[/cyan]. Compare two files\n"
            "  [cyan]5[/cyan]. Scan a directory (with optional JSON/CSV/TXT export)\n"
            "  [cyan]6[/cyan]. Compare two hash strings\n"
            "  [cyan]0[/cyan]. Exit"
        )
        choice = Prompt.ask("\n[bold cyan]Selection[/bold cyan]", choices=["0", "1", "2", "3", "4", "5", "6"])

        try:
            if choice == "0":
                console.print("[dim]Goodbye![/dim]")
                break
            elif choice == "1":
                _handle_text()
            elif choice == "2":
                _handle_file()
            elif choice == "3":
                _handle_verify()
            elif choice == "4":
                _handle_compare()
            elif choice == "5":
                _handle_directory()
            elif choice == "6":
                _handle_match()
        except (FileNotFoundError, PermissionError, ValueError) as exc:
            console.print(f"[bold red][ERROR][/bold red] {exc}")
