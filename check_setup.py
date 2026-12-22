"""Check that this computer is ready for the project. Run: python check_setup.py"""
import importlib
import sys

LIBRARIES = ["duckdb", "polars", "pyarrow", "pandera.polars", "streamlit"]


def main() -> int:
    ok = sys.version_info >= (3, 11)
    print(f"{'OK  ' if ok else 'FAIL'} Python {sys.version.split()[0]} (needs 3.11 or higher)")
    for name in LIBRARIES:
        try:
            importlib.import_module(name)
            print(f"OK   {name}")
        except ImportError as error:
            ok = False
            print(f"FAIL {name}: {error}")
    print("Ready." if ok else "Not ready: fix the FAIL lines above.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
