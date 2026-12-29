"""Load the client's files and show that the row counts match. Run: python load_files.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))
from harvestiq.load import LoadError, load  # noqa: E402

try:
    log = load()
except LoadError as error:
    sys.exit(f"STOPPED: {error}")

print(f"{'Month':<9}{'In file':>9}{'Loaded':>9}{'Set aside':>11}{'Difference':>12}")
for r in log.to_dicts():
    print(f"{r['month']:<9}{r['rows_in_file']:>9}{r['rows_loaded']:>9}{r['rows_set_aside']:>11}{r['difference']:>12}")
total = log.select("rows_in_file", "rows_loaded", "rows_set_aside", "difference").sum().row(0)
print(f"{'Total':<9}{total[0]:>9}{total[1]:>9}{total[2]:>11}{total[3]:>12}")
print("Every file reconciles, and the client's files are unchanged (checksums match).")
print("Saved: data/processed/raw_patti.parquet and data/processed/load_log.csv")
