"""Load the client's files and show that the row counts match. Run: python load_files.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))
from harvestiq.load import LoadError, load  # noqa: E402

try:
    result = load()
except LoadError as error:
    sys.exit(f"STOPPED: {error}")

print(f"{'Month':<9}{'In file':>9}{'Loaded':>9}")
for row in result.to_dicts():
    print(f"{row['month']:<9}{row['rows_in_file']:>9}{row['rows_loaded']:>9}")
print(f"{'Total':<9}{result['rows_in_file'].sum():>9}{result['rows_loaded'].sum():>9}")
print("Every file reconciles.")
