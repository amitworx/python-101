"""Chapter 22.5 project: pull structured data out of invoices, check it, and save it as CSV.

Run it (uses recorded answers without an API key; set ANTHROPIC_API_KEY to call Claude):
    uv run chapters/ch22-structured-output-and-tools/05-project-invoice-extractor/extractor.py
    uv run .../extractor.py path/to/invoices --out output/invoices.csv
"""

import argparse
import csv
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol

import anthropic
from invoice_models import Invoice
from pydantic import ValidationError

MODEL = "claude-opus-5-5"
HERE = Path(__file__).parent

SYSTEM = """You extract data from invoices for an accounts team.
Copy every value exactly as printed, including any arithmetic mistakes: never correct a number.
Dates become YYYY-MM-DD; amounts are plain numbers without currency symbols or commas.
Use null for anything the invoice doesn't show."""


class Extractor(Protocol):
    def __call__(self, name: str, text: str) -> Invoice: ...


@dataclass
class ClaudeExtractor:
    client: anthropic.Anthropic = field(default_factory=anthropic.Anthropic)

    def __call__(self, name: str, text: str) -> Invoice:
        response = self.client.messages.parse(
            model=MODEL,
            max_tokens=4096,
            system=SYSTEM,
            messages=[{"role": "user", "content": f"<invoice>\n{text}\n</invoice>"}],
            output_format=Invoice,
        )
        if response.parsed_output is None:
            raise ValueError(
                f"no structured output (stop reason: {response.stop_reason})"
            )
        return response.parsed_output


@dataclass
class RecordedExtractor:
    """Replays answers saved from earlier runs: free, fast and repeatable."""

    folder: Path = HERE / "data" / "recorded"

    def __call__(self, name: str, text: str) -> Invoice:
        return Invoice.model_validate_json(
            (self.folder / f"{name}.json").read_text(encoding="utf-8")
        )


@dataclass
class Result:
    file: str
    invoice: Invoice | None = None
    problems: list[str] = field(default_factory=list)
    error: str = ""

    @property
    def status(self) -> str:
        return "error" if self.error else "check" if self.problems else "ok"


def process(folder: Path, extract: Extractor) -> list[Result]:
    results = []
    for path in sorted(folder.glob("*.txt")):
        try:
            invoice = extract(path.stem, path.read_text(encoding="utf-8"))
        except (ValidationError, ValueError, anthropic.APIError, OSError) as exc:
            # one bad file shouldn't stop the batch
            results.append(
                Result(
                    path.name, error=f"{type(exc).__name__}: {str(exc).splitlines()[0]}"
                )
            )
            continue
        results.append(Result(path.name, invoice, invoice.problems()))
    return results


COLUMNS = [
    "file",
    "status",
    "vendor",
    "vendor_gstin",
    "invoice_number",
    "issued",
    "due",
    "currency",
    "items",
    "subtotal",
    "tax",
    "total",
    "notes",
]


def write_csv(results: list[Result], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        for r in results:
            row: dict[str, object] = {
                "file": r.file,
                "status": r.status,
                "notes": r.error or "; ".join(r.problems),
            }
            if r.invoice:
                row |= r.invoice.model_dump(include=set(COLUMNS)) | {
                    "items": len(r.invoice.items)
                }
            writer.writerow(row)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Extract invoices to CSV.")
    parser.add_argument(
        "folder", nargs="?", type=Path, default=HERE / "data" / "invoices"
    )
    parser.add_argument("--out", type=Path, default=HERE / "output" / "invoices.csv")
    parser.add_argument("--offline", action="store_true", help="use recorded answers")
    args = parser.parse_args(argv)

    offline = args.offline or not os.environ.get("ANTHROPIC_API_KEY")
    extract: Extractor = RecordedExtractor() if offline else ClaudeExtractor()
    print(f"Extracting with {'recorded answers' if offline else MODEL}...")
    results = process(args.folder, extract)
    for r in results:
        inv = r.invoice
        summary = (
            f"{inv.vendor}, {inv.invoice_number}, ₹{inv.total:,}" if inv else r.error
        )
        print(f"  {r.status:<5} {r.file:<28} {summary}")
        for problem in r.problems:
            print(f"        ! {problem}")
    write_csv(results, args.out)
    shown = (
        args.out.relative_to(Path.cwd())
        if args.out.is_relative_to(Path.cwd())
        else args.out
    )
    print(f"Saved {len(results)} rows to {shown}")


if __name__ == "__main__":
    main()
