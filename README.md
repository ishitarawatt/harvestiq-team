# HarvestIQ Phase 1: Data Foundation and Market Analytics

A data and analytics platform for Panchganga Gul Adat, a jaggery commission agency in Kolhapur.
It will turn twelve months of the client's auction and payment files into one checked picture of the year, and compare it with public market prices.

It aims to answer three questions:

1. Which packs and grades earn the most?
2. How fair are the auctions, compared with the Kolhapur yard price for the same colour grade on the same day?
3. How much money is stuck with each trader, and what does it cost in interest?

**Status:** week 1, project set up. The data pipeline and dashboard are not built yet.

## Set up

You need Python 3.11 or higher and Git. Run these inside the project folder.

Windows (PowerShell):

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python check_setup.py
```

Mac or Linux:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python check_setup.py
```

The last command should end with `Ready.` Run the tests with `pytest`.

## Folders

| Folder | What goes in it |
|---|---|
| `data/raw/` | The client's monthly files, exactly as received |
| `data/market/` | Agmarknet downloads, never edited by hand |
| `data/processed/` | Parquet files the pipeline creates |
| `src/harvestiq/` | Python code: loading, validation, market data, dashboard |
| `sql/` | Documented SQL that builds the clean tables |
| `tests/` | Automatic tests |
| `docs/` | Design document, data quality note, findings report |

## Data rule

**This repository is public. Never commit client data or personal details.**
Git ignores everything in `data/`, so each member downloads the client files and puts them in `data/raw/`.
Farmers appear only as codes in code, logs, screenshots and reports.

## Stack

Python, DuckDB over Parquet, Polars, pandera, Streamlit, GitHub Actions. Docker will be added with the pipeline.

## How we work

1. Create a branch for each task: `git checkout -b your-name/short-task-name`
2. Commit small changes from your own GitHub account.
3. Open a pull request and have one teammate review it before merging into `main`.

## Team

One named owner for each area. Fill this in together.

| Area | Owner |
|---|---|
| Repository and environment | Ishita Rawat |
| Loading | |
| Validation | |
| Market data | |
| Dashboard | |
