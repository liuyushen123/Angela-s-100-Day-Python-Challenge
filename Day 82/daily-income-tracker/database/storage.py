"""Read and write records in income_data.csv.

The CSV keeps the columns date, source, amount, note, which the notebooks
also read. The UI should only go through these functions to change the file.
"""

import csv
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

CSV_PATH = Path(__file__).resolve().parent / "income_data.csv"
FIELDNAMES = ["date", "source", "amount", "note"]
SOURCES = ("Tips", "Expenses")
ONE_PER_DAY = {"Tips"}  # a day off is recorded as Tips with amount 0
LINE_END = "\r\n"  # match the line endings already in the file


@dataclass(frozen=True)
class Record:
    day: date
    source: str
    amount: Decimal
    note: str = ""


def parse_date(text: str) -> date:
    try:
        return date.fromisoformat(text.strip())
    except ValueError:
        raise ValueError("日期格式应为 YYYY-MM-DD，例如 2026-12-23") from None


def parse_amount(text: str) -> Decimal:
    cleaned = text.strip().replace("$", "").replace(",", "")
    try:
        amount = Decimal(cleaned)
    except InvalidOperation:
        raise ValueError("金额必须是数字，例如 215.50") from None
    if not amount.is_finite():
        raise ValueError("金额必须是数字，例如 215.50")
    if amount < 0:
        raise ValueError("金额不能是负数")
    if amount != amount.quantize(Decimal("0.01")):
        raise ValueError("金额最多两位小数")
    return amount


def load_records(path: Path | None = None) -> list[Record]:
    path = path or CSV_PATH
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as file:
        return [
            Record(
                day=parse_date(row["date"]),
                source=row["source"],
                amount=parse_amount(row["amount"]),
                note=row.get("note") or "",
            )
            for row in csv.DictReader(file)
        ]


def add_record(record: Record, path: Path | None = None) -> None:
    """Validate a record and append it to the CSV."""
    path = path or CSV_PATH
    if record.source not in SOURCES:
        raise ValueError(f"类型必须是 {' / '.join(SOURCES)} 之一")
    if record.source == "Expenses" and record.amount == 0:
        raise ValueError("支出金额不能是 0")
    if record.source in ONE_PER_DAY and any(
        r.day == record.day and r.source == record.source for r in load_records(path)
    ):
        raise ValueError(f"{record.day} 已经有一条 {record.source} 记录了")

    note = " ".join(record.note.split())  # one line, no extra spaces
    row = [record.day.isoformat(), record.source, f"{record.amount:.2f}", note]

    is_new = not path.exists() or path.stat().st_size == 0
    if not is_new:
        with path.open("rb") as file:
            file.seek(-1, 2)
            needs_line_end = file.read(1) != b"\n"
    with path.open("a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator=LINE_END)
        if is_new:
            writer.writerow(FIELDNAMES)
        elif needs_line_end:
            file.write(LINE_END)
        writer.writerow(row)
