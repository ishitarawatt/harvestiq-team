"""Made-up rows only. No client data is needed to run these tests."""
import zipfile

import polars as pl
import pytest

from harvestiq import load as l

ROW = ["PG00001", "10-12-2025", "Patti", "F1001", "Made Up", "9000000001", "Kagal", "Rawa", "No. 1",
       "010", "Qtl", "4000.0", "40000", "Market yard", "", "", "3 %", "Rs 10"]


def csv_text(*rows, header=l.COLUMNS):
    return "\r\n".join(",".join(r) for r in [header, *rows]) + "\r\n"


@pytest.fixture
def folder(tmp_path):
    raw = tmp_path / "raw"
    raw.mkdir()
    for number, month in enumerate(l.EXPECTED_MONTHS, start=1):
        (raw / f"patti_{month}.csv").write_bytes(csv_text(*[ROW] * number).encode())
    return raw


def test_twelve_files_reconcile(folder, tmp_path):
    result = l.load(folder, tmp_path / "out")
    assert result["month"].to_list() == l.EXPECTED_MONTHS
    assert result["rows_in_file"].to_list() == result["rows_loaded"].to_list() == list(range(1, 13))
    assert result["difference"].to_list() == [0] * 12


def test_the_load_log_is_saved_without_personal_data(folder, tmp_path):
    l.load(folder, tmp_path / "out")
    text = (tmp_path / "out" / "load_log.csv").read_text()
    assert len(text.splitlines()) == 13
    assert "Made Up" not in text and "9000000001" not in text


def test_the_client_files_are_not_changed(folder, tmp_path):
    before = l.checksums(folder)
    l.load(folder, tmp_path / "out")
    assert len(before) == 12 and l.checksums(folder) == before


def test_a_file_that_changes_during_the_load_stops_it(folder, tmp_path, monkeypatch):
    seen = iter([{"a.csv": "1"}, {"a.csv": "2"}])
    monkeypatch.setattr(l, "checksums", lambda folder: next(seen))
    with pytest.raises(l.LoadError, match="changed on disk"):
        l.load(folder, tmp_path / "out")
    assert not (tmp_path / "out" / "raw_patti.parquet").exists()


def test_values_are_kept_exactly_as_written(folder, tmp_path):
    l.load(folder, tmp_path / "out")
    raw = pl.read_parquet(tmp_path / "out" / "raw_patti.parquet")
    assert list(raw.select(l.COLUMNS).row(0)) == ROW
    assert raw["file_row"][0] == 2


def test_the_zip_gives_the_same_result(folder, tmp_path):
    loose = l.load(folder, tmp_path / "a")
    zipped = tmp_path / "zipped"
    zipped.mkdir()
    with zipfile.ZipFile(zipped / "client.zip", "w") as archive:
        for path in folder.glob("*.csv"):
            archive.write(path, f"files/{path.name}")
    assert l.load(zipped, tmp_path / "b").equals(loose)


def test_a_missing_month_stops_the_load(folder, tmp_path):
    (folder / "patti_2026_03.csv").unlink()
    with pytest.raises(l.LoadError, match="2026_03"):
        l.load(folder, tmp_path / "out")


def test_two_files_for_one_month_stop_the_load(folder, tmp_path):
    (folder / "copy_2026_03.csv").write_text(csv_text(ROW))
    with pytest.raises(l.LoadError, match="two files"):
        l.load(folder, tmp_path / "out")


def test_wrong_header_stops_the_load(folder, tmp_path):
    (folder / "patti_2026_03.csv").write_text(csv_text(ROW, header=l.COLUMNS[::-1]))
    with pytest.raises(l.LoadError, match="patti_2026_03.csv"):
        l.load(folder, tmp_path / "out")


def test_a_broken_row_is_named_without_personal_data(folder, tmp_path):
    (folder / "patti_2026_03.csv").write_text(csv_text(ROW, ROW[:-1]))
    with pytest.raises(l.LoadError, match="patti_2026_03.csv row 3") as error:
        l.load(folder, tmp_path / "out")
    assert "Made Up" not in str(error.value) and "9000000001" not in str(error.value)


def test_counts_that_differ_stop_the_load_and_save_nothing(folder, tmp_path, monkeypatch):
    monkeypatch.setattr(l, "count_rows", lambda contents: 99)
    with pytest.raises(l.LoadError, match="do not reconcile"):
        l.load(folder, tmp_path / "out")
    assert not (tmp_path / "out" / "raw_patti.parquet").exists()


def test_an_empty_folder_says_what_to_do(tmp_path):
    with pytest.raises(l.LoadError, match="data/raw"):
        l.load(tmp_path, tmp_path / "out")
