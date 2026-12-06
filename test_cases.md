# Sahulat Smart Booking Assistant ? Test Cases

## CLI Version Tests (app.py)

All CLI tests below were **actually executed** against the real `app.py`, `data/services.csv`, and `data/providers.csv`. No results were invented.

**Test environment**

- Python 3.14.6
- pandas 3.1.2
- Windows (PowerShell), command run from the `Sahulat_Project` folder
- Tests were run on a clean copy of `saved/estimates.json`. The original file was backed up first and restored exactly afterward.

**Service list numbers used in tests** (from `show_all_services`):

- `12` = `S001` AC Repair
- `16` = `S005` Carpenter

**Area list numbers used in tests** (from `get_area_list`):

- `1` = Clifton
- `9` = Nazimabad

---

### TC-01 ? Normal: view estimates when none are saved

| Field | Details |
|---|---|
| Type | Normal |
| Input | `2` (View saved estimates), then `3` (Exit) |
| Expected Result | The app prints `No saved estimates yet.` and exits cleanly |
| Actual Result | Printed `No saved estimates yet.` and then `Goodbye!` |
| Status | **PASS** |

---

### TC-02 ? Normal: find a service and save with a chosen provider

| Field | Details |
|---|---|
| Type | Normal |
| Input | `1` (Find provider) ? `12` (AC Repair) ? `1` (Clifton) ? `1` (first ranked provider) ? `3` (Exit) |
| Expected Result | Show AC Repair price range, list matching providers ranked correctly, and save the estimate |
| Actual Result | Showed `Estimated price for AC Repair: PKR 2,500 - 6,000`. Listed `1. Hamza Zaidi (P0032) Rating: 4.44, 16 years, Not verified` and `2. Junaid Memon (P0042) Rating: 3.51, 12 years, Not verified`. Printed `Estimate saved to saved\estimates.json` |
| Status | **PASS** |

---

### TC-03 ? Normal: save an estimate without a provider (`none`)

| Field | Details |
|---|---|
| Type | Normal |
| Input | `1` ? `12` (AC Repair) ? `1` (Clifton) ? `none` ? `3` |
| Expected Result | Save the estimate with `"provider": null` |
| Actual Result | Printed `Estimate saved to saved\estimates.json`. When viewed later (TC-06), this record showed `Provider: none selected` |
| Status | **PASS** |

---

### TC-04 ? Edge: no provider matches the selected area

| Field | Details |
|---|---|
| Type | Edge (no-provider-match) |
| Input | `1` ? `16` (Carpenter) ? `9` (Nazimabad) ? `y` ? `3` |
| Expected Result | Show the price range, print a no-provider message, and offer to save a price-only estimate |
| Actual Result | Showed `Estimated price for Carpenter: PKR 1,000 - 4,000`, then `No providers cover this area for this service.`, then the prompt `Save this price estimate without a provider? (y/n):`. After `y`, printed `Estimate saved to saved\estimates.json` |
| Status | **PASS** |

---

### TC-05 ? Invalid and out-of-range input

| Field | Details |
|---|---|
| Type | Invalid |
| Input | `9` (invalid menu) ? `1` ? `99` (invalid service number) ? `abc` (invalid service ID) ? `12` (valid service) ? `99` (invalid area number) ? `abc` (invalid area name) ? `1` (valid area) ? `99` (invalid provider number) ? `none` (save without provider) ? `3` |
| Expected Result | Each invalid entry should be rejected with a friendly message and the app should keep asking |
| Actual Result | `Invalid option. Please enter 1, 2, or 3.` / `Please enter a number between 1 and 17.` / `Service not found. Please try again.` / `Please enter a number between 1 and 12.` / `Area not found. Please try again.` / `Please enter a number between 1 and 2.` Then `Estimate saved to saved\estimates.json` |
| Status | **PASS** |

---

### TC-06 ? JSON saving and loading

| Field | Details |
|---|---|
| Type | Edge (JSON save/load) |
| Input | `2` (View saved estimates) after completing TC-02, TC-03 and TC-04, then `3` |
| Expected Result | Load the saved JSON and display all three estimates, including `none selected` for null providers |
| Actual Result | Printed `Saved estimates (3):` with: (1) `AC Repair [S001]`, Area `Clifton`, `Provider: Hamza Zaidi (P0032), Rating 4.44, 16 yrs, Not verified`; (2) `Carpenter [S005]`, Area `Nazimabad`, `Provider: none selected`; (3) `AC Repair [S001]`, Area `Clifton`, `Provider: none selected` |
| Status | **PASS** |

---

### TC-07 ? Edge: area matching is case-insensitive

| Field | Details |
|---|---|
| Type | Edge (case-insensitive matching) |
| Input | `1` ? `12` (AC Repair) ? `clifton` (lowercase area name) ? `none` ? `3` |
| Expected Result | Lowercase `clifton` should match `Clifton` and list the same providers |
| Actual Result | Showed `Estimated price for AC Repair: PKR 2,500 - 6,000`, then listed `1. Hamza Zaidi (P0032)` and `2. Junaid Memon (P0042)`, then `Estimate saved to saved\estimates.json` |
| Status | **PASS** |

---

### TC-08 ? Edge: missing, empty, corrupted, and non-list JSON

| Field | Details |
|---|---|
| Type | Edge (JSON error handling) |
| Input | Call `app.load_estimates()` on (a) a missing file, (b) a file containing `this is not json`, (c) an empty file, (d) a file containing `{"not": "a list"}` |
| Expected Result | Return an empty list without crashing; warn for corrupted or non-list content |
| Actual Result | missing ? `[]`; corrupt ? `Warning: estimates file is corrupted. Starting fresh.` then `[]`; empty ? `[]`; not a list ? `Warning: estimates file is not a list. Starting fresh.` then `[]` |
| Status | **PASS** |

---

### TC-09 ? Edge: missing CSV file and missing columns

| Field | Details |
|---|---|
| Type | Edge (data-file error handling) |
| Input | Point `app.SERVICES_PATH` to `data/does_not_exist.csv` and call `app.load_data()`; call `app.validate_columns()` with a table missing a required column |
| Expected Result | Show friendly error messages and return safely instead of crashing |
| Actual Result | `Error: required file not found -> data/does_not_exist.csv` then `(None, None)`; `Error: test.csv is missing these columns: b` then `False` |
| Status | **PASS** |

---

## Streamlit Version Tests (streamlit_app.py)

All Streamlit tests below were **actually executed** using Streamlit's `AppTest` (which runs `streamlit_app.py` as a testable app script) against a temporary copy of the project with a clean `saved/estimates.json`. The real project's `saved/estimates.json` was not modified by these automated tests. No results were invented.

**Test environment**

- Python 3.14.6
- pandas 3.1.2
- Streamlit 1.68.0
- Windows (PowerShell)

---

### ST-01 ? Service selection and area selection

| Field | Details |
|---|---|
| Type | Normal |
| Input | Open the app; inspect the service and area dropdowns. |
| Expected Result | Service dropdown lists 17 services including `Home Services - AC Repair (S001)`; area dropdown lists 12 Karachi areas including `Clifton`. |
| Actual Result | Service options count=17; contains AC Repair (S001)=True. Area options count=12; contains Clifton=True. |
| Status | **PASS** |

---

### ST-02 ? Find matching providers and display price range

| Field | Details |
|---|---|
| Type | Normal |
| Input | Select `Home Services - AC Repair (S001)` and `Clifton`; click `Find Providers`. |
| Expected Result | Shows PKR 2,500 - PKR 6,000 for AC Repair in Clifton; shows ranked providers Hamza Zaidi (P0032) and Junaid Memon (P0042) with rating/experience/verification; provider dropdown includes save-without-provider option. |
| Actual Result | Price shown=True. Provider options=`['Save without selecting a provider', 'Hamza Zaidi (P0032)', 'Junaid Memon (P0042)']`. Provider cards include Hamza/Junaid IDs=True. |
| Status | **PASS** |

---

### ST-03 ? No matching providers

| Field | Details |
|---|---|
| Type | Edge (no-provider-match) |
| Input | Select `Home Services - Carpenter (S005)` and `Nazimabad`; click `Find Providers`. |
| Expected Result | Shows no-match warning, shows price range PKR 1,000 - 4,000, and offers `Save Estimate Without Provider` button. |
| Actual Result | No-match warning=True. Price shown=True. Save-without-provider button present=True. |
| Status | **PASS** |

---

### ST-04 ? Save estimate without provider (no-match case)

| Field | Details |
|---|---|
| Type | Edge (save without provider) |
| Input | From ST-03 state, click `Save Estimate Without Provider`. |
| Expected Result | Success message shown; `estimates.json` has 1 record for S005/Nazimabad with provider null. |
| Actual Result | Success message=True. Record count=1. Record=`('S005', 'Nazimabad', None)`. |
| Status | **PASS** |

---

### ST-05 ? Save estimate with selected provider

| Field | Details |
|---|---|
| Type | Normal |
| Input | Select AC Repair + Clifton, find providers, choose `Hamza Zaidi (P0032)`, click `Save Estimate`. |
| Expected Result | Success message names Hamza Zaidi; `estimates.json` has 2 records; last record provider is P0032 (Hamza Zaidi). |
| Actual Result | Success message=True. Record count=2. Last provider=`Hamza Zaidi (P0032)`. |
| Status | **PASS** |

---

### ST-06 ? Save estimate without selecting provider (providers exist)

| Field | Details |
|---|---|
| Type | Normal |
| Input | Select AC Repair + Clifton, find providers, keep default `Save without selecting a provider`, click `Save Estimate`. |
| Expected Result | Success message indicates saved without provider; `estimates.json` has 3rd record with provider null. |
| Actual Result | Success message=True. Record count=3. Last record provider=`None`. |
| Status | **PASS** |

---

### ST-07 ? View saved estimates

| Field | Details |
|---|---|
| Type | Normal |
| Input | Open app with 3 pre-saved estimates in `saved/estimates.json`. |
| Expected Result | Saved Estimates section shows 3 expanders including Carpenter/Nazimabad and AC Repair/Clifton; expanded details show saved time, area, price range, and provider/none. |
| Actual Result | Expander count=3. Labels included `AC Repair (S001) - Clifton` (2 records) and `Carpenter (S005) - Nazimabad` (1 record). Expanded details included `Saved at`, `Area`, `Price range`, and `Provider: None selected` (verified by inspecting rendered expander content). |
| Status | **PASS** |

---

### ST-08 ? Duplicate save prevention (session state)

| Field | Details |
|---|---|
| Type | Edge (Streamlit rerun/duplicate click) |
| Input | Save same estimate (AC Repair/Clifton/no provider) then click `Save Estimate` again with same selection. |
| Expected Result | Second click does not create another JSON record; app shows `This estimate was already saved.` |
| Actual Result | Count after first save=4, after second click=4. Duplicate message shown=True. Message=`This estimate was already saved.` |
| Status | **PASS** |

---

## Summary

| Test | Version | Type | Status |
|---|---|---|---|
| TC-01 View empty estimates | CLI | Normal | PASS |
| TC-02 Save with chosen provider | CLI | Normal | PASS |
| TC-03 Save without provider | CLI | Normal | PASS |
| TC-04 No provider match | CLI | Edge | PASS |
| TC-05 Invalid input | CLI | Invalid | PASS |
| TC-06 JSON saving/loading | CLI | Edge | PASS |
| TC-07 Case-insensitive area | CLI | Edge | PASS |
| TC-08 Corrupted/empty/missing JSON | CLI | Edge | PASS |
| TC-09 Missing CSV / columns | CLI | Edge | PASS |
| ST-01 Service and area selection | Streamlit | Normal | PASS |
| ST-02 Find providers + price range | Streamlit | Normal | PASS |
| ST-03 No matching providers | Streamlit | Edge | PASS |
| ST-04 Save without provider (no match) | Streamlit | Edge | PASS |
| ST-05 Save with selected provider | Streamlit | Normal | PASS |
| ST-06 Save without provider (providers exist) | Streamlit | Normal | PASS |
| ST-07 View saved estimates | Streamlit | Normal | PASS |
| ST-08 Duplicate save prevention | Streamlit | Edge | PASS |

**17 of 17 tests passed.**
