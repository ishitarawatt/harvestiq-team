"""Week 2, task 1: load the client's twelve monthly files exactly as received.

Nothing is cleaned here. Every value stays text, so later steps can always be
checked against what the client wrote. Messages name the file and row, never a person.
"""
import csv
import hashlib
import io
import re
import zipfile
from pathlib import Path

import duckdb
import polars as pl

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"

# December 2025 to November 2026
EXPECTED_MONTHS = ["2025_12"] + [f"2026_{month:02d}" for month in range(1, 12)]

COLUMNS = [
    "TXN_NO", "TXN_DATE", "TYPE", "PARTY_CODE", "PARTY_NAME", "MOBILE", "VILLAGE", "VARIETY",
    "GRADE", "QTY", "UNIT", "RATE", "AMOUNT", "MARKET", "PAY_DATE", "REMARKS", "COMMISSION", "HAMALI",
]
SCHEMA = {"month": pl.String, "file": pl.String, "file_row": pl.Int64, **{name: pl.String for name in COLUMNS}}


class LoadError(Exception):
    """Loading stopped. The message never contains names or phone numbers."""


def checksums(folder: Path = RAW) -> dict[str, str]:
    """A fingerprint (SHA-256) of every client file on disk. It changes if one byte changes."""
    paths = [path for path in sorted(folder.iterdir()) if path.suffix.lower() in (".zip", ".csv")]
    return {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in paths}


def find_files(folder: Path = RAW) -> dict[str, tuple[str, bytes]]:
    """Return {month: (file name, contents)} from the client's ZIP or loose CSV files."""
    found: list[tuple[str, bytes]] = []
    for path in sorted(folder.glob("*.zip")):
        with zipfile.ZipFile(path) as archive:
            found += [(Path(n).name, archive.read(n)) for n in archive.namelist() if n.lower().endswith(".csv")]
    found += [(path.name, path.read_bytes()) for path in sorted(folder.glob("*.csv"))]
    if not found:
        raise LoadError("No client files found. Put the client's ZIP in data/raw")

    files: dict[str, tuple[str, bytes]] = {}
    for name, contents in found:
        match = re.search(r"20\d\d_\d\d", name)
        if not match:
            raise LoadError(f"{name}: cannot tell the month from the file name")
        if match[0] in files:
            raise LoadError(f"{name}: there are two files for {match[0]}")
        files[match[0]] = (name, contents)

    if sorted(files) != EXPECTED_MONTHS:
        missing = sorted(set(EXPECTED_MONTHS) - set(files))
        extra = sorted(set(files) - set(EXPECTED_MONTHS))
        raise LoadError(f"Expected twelve months. Missing: {missing}. Not expected: {extra}")
    return dict(sorted(files.items()))


def read_file(month: str, name: str, contents: bytes) -> pl.DataFrame:
    """Read one file. Row numbers match the file when opened in Excel: the header is row 1."""
    reader = csv.reader(io.StringIO(contents.decode("utf-8-sig"), newline=""), strict=True)
    if next(reader, None) != COLUMNS:
        raise LoadError(f"{name}: the 18 columns are not the ones agreed")
    rows = []
    for file_row, values in enumerate(reader, start=2):
        if len(values) != len(COLUMNS):
            raise LoadError(f"{name} row {file_row}: found {len(values)} columns, expected {len(COLUMNS)}")
        rows.append([month, name, file_row, *values])
    return pl.DataFrame(rows, schema=SCHEMA, orient="row")


def count_rows(contents: bytes) -> int:
    """Count data rows straight from the file, without the reader above, as a second opinion."""
    return sum(1 for line in contents.splitlines() if line.strip()) - 1


def load(folder: Path = RAW, out: Path = PROCESSED) -> pl.DataFrame:
    """Load all files into raw_patti, save a load log and return it (one line per file)."""
    before = checksums(folder)
    files = find_files(folder)
    raw = pl.concat([read_file(month, name, contents) for month, (name, contents) in files.items()])

    out.mkdir(parents=True, exist_ok=True)
    target = out / "raw_patti.parquet"
    raw.write_parquet(target)

    # Count again from the saved table, so the check covers what was really stored.
    stored = dict(duckdb.execute("SELECT file, count(*) FROM read_parquet(?) GROUP BY file", [str(target)]).fetchall())
    log = pl.DataFrame([
        {
            "month": month,
            "file": name,
            "rows_in_file": count_rows(contents),
            "rows_loaded": stored.get(name, 0),
            "rows_set_aside": 0,  # loading keeps every row; copies and test entries are set aside in the next step
            "sha256": hashlib.sha256(contents).hexdigest(),
        }
        for month, (name, contents) in files.items()
    ]).with_columns(
        difference=pl.col("rows_in_file") - pl.col("rows_loaded") - pl.col("rows_set_aside"),
    )
    wrong = log.filter(pl.col("difference") != 0)
    if wrong.height:
        target.unlink()
        details = "; ".join(f"{r['file']}: {r['rows_in_file']} in file, {r['rows_loaded']} loaded" for r in wrong.to_dicts())
        raise LoadError(f"Row counts do not reconcile. {details}")
    if checksums(folder) != before:
        target.unlink()
        raise LoadError("A client file changed on disk while it was being loaded. Run the load again")
    log.write_csv(out / "load_log.csv")
    return log
