"""Prove the main tools work together: Polars -> Parquet -> DuckDB -> pandera."""
import duckdb
import pandera.polars as pa
import polars as pl
import pytest

import check_setup

SCHEMA = pa.DataFrameSchema({"quantity": pa.Column(pl.Float64, pa.Check.gt(0))})


def test_environment_is_ready():
    assert check_setup.main() == 0


def test_duckdb_reads_parquet(tmp_path):
    path = tmp_path / "sample.parquet"
    pl.DataFrame({"quantity": [10.0, 20.0]}).write_parquet(path)
    total = duckdb.execute(
        "SELECT sum(quantity) FROM read_parquet(?)", [str(path)]
    ).fetchone()[0]
    assert total == 30.0


def test_pandera_rejects_a_bad_value():
    SCHEMA.validate(pl.DataFrame({"quantity": [10.0]}))
    with pytest.raises(pa.errors.SchemaError):
        SCHEMA.validate(pl.DataFrame({"quantity": [-1.0]}))
