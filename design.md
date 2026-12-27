# Panchganga Gul Adat: design document, Release 1.0

Project code: HarvestIQ. Version 0.7, 27 December 2026.

| Status | Date |
| --- | --- |
| Sent to client for approval | 26 December 2026 |
| Client reply | 26 December 2026: two rounds of changes requested |
| Written approval received | 26 December 2026, for the first slice only; given on the basis of our summary |

**The first slice may be built. Nothing past it may be built until we go back to the client.**

## What cannot be shown

**We cannot show how early each farmer was paid.** The files do not record which trader bought which farmer's lot. It follows that we also cannot show days paid early by trader, or the interest cost of paying early. None of these will appear as a result on the dashboard or in the report.

Interest cost of paying farmers early is left out, since the files do not support it.

## Open point: quantity gap

Quantities sold to traders (71,424 quintals) exceed quantities from farmers (49,386 quintals) by 22,038 quintals. The files do not explain the gap. This is an open point, not a result. It will not be reported as a finding, stock or profit.

## Farmer-to-trader links

| Link type | Links | Share of 833 trader sales | Confirmed match |
| --- | --- | --- | --- |
| Same date, pack, grade and quantity | 0 | 0% | none |
| Fallback: oldest unmatched | 833 | 100% | no |

The fallback links cover 833 of 3,357 farmer lots (24.8%), and none has the same quantity on both sides. **No farmer-to-trader link is a confirmed match.** `lot_link.csv` lists every link, marked as a fallback.

## Your rules as applied

- **Blank commission is 3 per cent:** applied to the 699 farmer rows with a blank, and to no other rows (column `commission_pct_used`). Trader rows carry no commission; we assume none is due (A18).
- **Powder is not compared and is shown apart:** 1,443 rows (1,148 farmer, 295 trader), column `powder_shown_apart`. No powder row will enter any yard price comparison, and a check on every build will enforce this. **Assumption A1:** Granule and Pavdar are treated as powder, as you allowed on 26 December. Maruti Powar must confirm it.

What we can show is what each trader still owes at each month-end, from the trader rows.

## Your decisions

1. A blank commission is 3 per cent.
2. Match by same date, pack, grade and quantity, else oldest unmatched.
3. Powder is not compared with a public price and is shown apart.
4. How early each farmer was paid is not presented as a result.
5. The interest cost of paying early is left out.

## Data flow

1. **Input files:** 12 monthly patti and sale CSV files (4,254 rows), used as received, and public Kolhapur gur prices and arrivals from Agmarknet.
2. **Cleaning steps:** load as text, apply written rules (dates, units, rates, names), run checks, give every row a status and reason.
3. **Output tables:** `raw_patti`, `row_status`, `fact_aavak`, `fact_vikri`, `dim_farmer`, `dim_trader`, `dim_pack`, `dim_grade`, `dim_calendar`, `public_price`, `lot_link`.

## Tables

Python loads the files into DuckDB, and documented SQL builds the tables. One command rebuilds everything.

| Table | One row per | Main contents |
| --- | --- | --- |
| raw_patti | file row | all columns as text, file, row number (private, never committed) |
| row_status | file row | loaded, corrected or set aside, with reason |
| fact_aavak | farmer lot | date, farmer code, pack, grade, quintals, rate, value, commission, hamali, date paid |
| fact_vikri | sale to a trader | date, trader code, pack, grade, quintals, rate, value, date paid |
| dim_farmer, dim_trader | party | code; village for farmers |
| dim_pack, dim_grade | pack, grade | each spelling mapped to one name |
| dim_calendar | date | month, weekday |
| public_price | market, date, variety | minimum, modal, maximum, arrivals, source |
| lot_link | farmer lot and sale pair | fallback links (oldest unmatched), none a confirmed match; not used for results |

## Row accounting

| Set-aside group | Rows | Reason |
| --- | --- | --- |
| Exact copy | 51 | identical in every column to an earlier row; the first is kept |
| Likely test entry | 13 | reuses another row's transaction number, with quantity 1 and a different name |

All 64 are named in `row_status.csv` by file, row number, transaction number and reason.

All 4,254 rows have one status: **2 loaded, 4,188 corrected, 64 set aside**. "Corrected" means a written rule converted, renamed or filled at least one value. The source files are not edited. `row_status.csv` lists every row with its status, corrections or set-aside reason, and flags.

A set-aside row is either an **exact copy** of an earlier row in every column, or a **likely test entry**: it reuses a transaction number with quantity 1 and a different name.

| Month | Received | Loaded | Corrected | Set aside: exact copies (file row numbers) | Set aside: test entries (file row numbers) |
| --- | --- | --- | --- | --- | --- |
| 2025-12 | 580 | 1 | 573 | 6: 127, 284, 350, 420, 461, 522 | 0 |
| 2026-01 | 594 | 0 | 585 | 6: 188, 432, 450, 493, 498, 524 | 3: 13, 159, 314 |
| 2026-02 | 604 | 0 | 599 | 4: 232, 296, 322, 508 | 1: 480 |
| 2026-03 | 442 | 0 | 438 | 4: 257, 324, 351, 443 | 0 |
| 2026-04 | 327 | 0 | 321 | 5: 177, 203, 250, 304, 311 | 1: 183 |
| 2026-05 | 249 | 0 | 242 | 6: 54, 121, 123, 167, 201, 202 | 1: 95 |
| 2026-06 | 126 | 0 | 121 | 4: 15, 76, 120, 122 | 1: 41 |
| 2026-07 | 116 | 0 | 109 | 6: 36, 70, 80, 90, 93, 100 | 1: 11 |
| 2026-08 | 128 | 0 | 124 | 2: 49, 81 | 2: 106, 122 |
| 2026-09 | 241 | 1 | 238 | 2: 175, 234 | 0 |
| 2026-10 | 323 | 0 | 319 | 3: 102, 286, 324 | 1: 183 |
| 2026-11 | 524 | 0 | 519 | 3: 134, 408, 498 | 2: 173, 331 |
| Total | 4254 | 2 | 4188 | 51 | 13 |

| Correction (loaded rows; one row can have several) | Rows |
| --- | --- |
| Date written in one format | 3,982 |
| Grade name standardised | 3,021 |
| Pack name standardised | 2,964 |
| Box or kg converted to quintals | 1,667 |
| Commission text standardised | 1,338 |
| Rate per kg converted to per quintal | 1,237 |
| Blank farmer commission set to 3% | 699 |
| "Rs 10" hamali read as 10 | 639 |
| Blank party code set to UNKNOWN | 185 |
| Impossible payment date left empty | 4 |

| Flag (row is loaded, value kept) | Rows |
| --- | --- |
| No payment date | 343 |
| AMOUNT differs from quantity x rate by over 0.15% | 137 |
| Paid before transaction date | 45 |
| Impossible payment date | 4 |

## Checks

These run on every build. A failure stops the run and names the file, row number and column, never the person. The known findings above are flagged and do not stop the run.

| Column or table | Passes when |
| --- | --- |
| Columns | all 18 are present in each file |
| TXN_DATE | a real date within the file's month |
| TYPE, UNIT, VARIETY, GRADE, MARKET | value is in the agreed list |
| QTY | above zero |
| RATE, after conversion | between Rs 1,000 and Rs 12,000 per quintal |
| COMMISSION | 2.5%, 3% or blank |
| HAMALI | 10, 12, 15 or blank |
| Clean tables | no name or mobile number in any column |
| Whole load | row counts reconcile to the files |

## Measures

Value means quantity x rate. Own sales are shown apart.

| Measure | Definition |
| --- | --- |
| Auction price per quintal | total value / total quintals, by day, pack and grade |
| Gap to yard price | (auction price - yard price) / yard price. Grade 1 uses the yard maximum, 2 the modal, 3 the minimum |
| Commission | value x commission rate, by pack, grade and month |
| Commission per auction day | commission / days on which that pack and grade was auctioned |
| Hamali | rate x boxes for box rows, otherwise rate x quintals |
| Outstanding by trader | sales up to month-end not paid by month-end, oldest first |
| Arrivals by village | farmer quintals by village and month |

Days paid early and interest cost are not measures in this release (see What cannot be shown). Powder is left out of the yard price comparison and shown apart.

## Public market data

Daily gur prices and arrivals at Kolhapur APMC, 1 December 2025 to 30 November 2026. Not yet downloaded.

- Main source: CEDA Agri Market Data (agmarknet.ceda.ashoka.edu.in)
- Latest weeks and spot checks: agmarknet.gov.in
- Second check: data.gov.in

Downloads are kept unchanged, with source and date. Missing days are listed, not filled.

## Build plan and targets

The first slice is all 12 files loaded with counts reconciled, plus one month of public prices joined. Work stops there until written approval.

Targets: dashboard opens in under 5 seconds; readable at 360 pixels wide; one-command rebuild on a clean machine; two runs give identical tables; no farmer name or phone number outside the raw files.

Tools: Python 3.11 or later, DuckDB over Parquet, pandas, pandera, Streamlit, Docker, GitHub Actions.

## Risks

| Risk | What we will do |
| --- | --- |
| Farmer lots cannot be linked to trader sales | Do not report early payment or interest; ask for filled auction registers |
| Unclear which rows were auctioned | Show results by MARKET value until confirmed |
| Public prices missing on some days | Show how many lots were compared |
| One yard price covers several packs | Show each pack separately |
| Amounts that do not match | Flag the rows and show their effect |
| No further export is planned | Agree what a daily dashboard check should show |

## Assumptions

None of these is settled. The names show who we suggest should confirm each one; questions go through Snehal Kulkarni.

| Ref | Assumption | Status | Who must confirm, and what |
| --- | --- | --- | --- |
| A1 | Powder includes Powder, Pavdar and Granule (1,443 loaded rows, 1,148 of them farmer rows). | Assumption; client allows it (26 December) | Maruti Powar: whether Granule and Pavdar are powder. |
| A2 | Cube includes Cube, 1 kg, Box 1kg and Ghan. Rawa includes Rawa, Ravva, 30 kg and Bucket. | Open | Maruti Powar: the pack groups. |
| A3 | Grade 1: No. 1, 1, Pivla, Best. Grade 2: No. 2, 2, Medium. Grade 3: No. 3, 3, Kala, Dark. | Open | Maruti Powar: the grade names. |
| A4 | Dates are read day first. An impossible payment date is left empty. | Open | Vinayak Joshi: how dates are written and the four impossible ones. |
| A5 | "2.5" in COMMISSION means 2.5 per cent. | Open | Vinayak Joshi: what 2.5 means. |
| A6 | Hamali is per box on box rows and per quintal otherwise. Blank means none. | Open | Vinayak Joshi: the hamali basis. |
| A7 | The first of identical rows is kept; later copies are set aside. | Open | Vinayak Joshi: that the 51 are true duplicates. |
| A8 | A reused transaction number with quantity 1 and a different name is a test entry. | Open | Vinayak Joshi: that the 13 are test entries. |
| A9 | Value is quantity x rate. AMOUNT is kept and differences are flagged. | Open | Vinayak Joshi: which figure is right when AMOUNT differs. |
| A10 | PAY_DATE is the day the farmer was paid (farmer rows) or the day the trader paid (trader rows). Blank means not recorded as paid. | Open | Vinayak Joshi: what PAY_DATE and a blank mean. |
| A11 | "Oldest unmatched" means the earliest unlinked farmer lot of the same pack and grade, dated on or before the sale. Ties go by transaction number. | Open | Snehal Kulkarni: this reading of the matching rule. |
| A13 | Grades 1, 2 and 3 are compared with the yard maximum, modal and minimum (rule 4), although R12 mentions modal only. | Open | Snehal Kulkarni: rule 4 or R12. |
| A14 | "own sale" in REMARKS marks your own sales, which are shown apart. | Open | Vinayak Joshi: how own sales are marked. |
| A15 | Comparison results are shown by MARKET value until you confirm which rows were auctioned. | Open | Snehal Kulkarni: which rows were auctioned. |
| A16 | A trader row is outstanding at month-end if it has no payment date by then. Part payments are not recorded. | Open | Vinayak Joshi: month-end dues and part payments. |
| A17 | A party with no code is grouped as UNKNOWN. | Open | Vinayak Joshi: who the uncoded parties are. |
| A18 | The 3 per cent commission rule applies to farmer rows. Trader rows carry no commission. | Open | Snehal Kulkarni: that commission is charged to farmers only. |
| A19 | Our auction price for the yard comparison comes from farmer rows, not trader rows. | Open | Snehal Kulkarni: which rows give our auction price. |

Interest cost is left out by your decision, so it is no longer listed as an assumption.

## Team owners

Each area has one owner. Every team member appears at least once, as owner or in support.

| Area | What it covers | Owner (one name) | Support |
| --- | --- | --- | --- |
| Loading | reading the 12 files and building the tables | | |
| Validation | checks, row status and tests | | |
| Market data | public prices and arrivals, missing days | | |
| Dashboard | screens for the partners, after the client agrees to go past the first slice | | |
