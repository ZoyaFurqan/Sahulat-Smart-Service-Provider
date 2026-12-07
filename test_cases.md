# Sahulat – Smart Service Provider Test Cases

All results below were **actually executed** on 2026-12-07 against the real project files. No result is invented.

## Test Environment

- Python 3.14.6
- pandas 3.1.2
- Streamlit 1.68.0
- Windows (PowerShell)
- Streamlit `AppTest` with temporary `bookings.json` and `customers.json` files so the project's real saved records were not polluted
- `saved/estimates.json` was read only; its 6 existing records were not modified
- Real server health check on `http://localhost:8511`

## Baseline Project Data

| Item | Actual Value |
|---|---|
| Services in `data/services.csv` | 17 |
| Providers in `data/providers.csv` | 180 |
| Categories | 4 (Home Services, Health, Bills & Top-ups, Education) |
| Karachi areas derived from providers | 12 |
| Existing saved estimates | 6 |

---

## Core Logic Tests (`app.py`)

### TL-01 – Load and clean real data

| Field | Details |
|---|---|
| Type | Normal |
| Input | `load_data_with_status()` then `clean_data()` |
| Expected | No error; 17 services, 180 providers, 12 areas |
| Actual | `error=''`; services 17; providers 180; areas 12 |
| Status | **PASS** |

### TL-02 – Pakistani mobile validation

| Field | Details |
|---|---|
| Type | Normal + Invalid |
| Input | `03001234567`, `+92 300 1234567`, `12345`, `0300-abcd` |
| Expected | First two valid; last two invalid |
| Actual | `True`, `True`, `False`, `False` |
| Status | **PASS** |

### TL-03 – Email and appointment-date validation

| Field | Details |
|---|---|
| Type | Normal + Invalid |
| Input | `a@b.com`, `bad`, `2099-01-01`, `2000-01-01`, `not-a-date` |
| Expected | Email valid/invalid as expected; future date valid; past and invalid dates rejected |
| Actual | Email `True`, `False`; date `True`, `False`, `False` |
| Status | **PASS** |

### TL-04 – Create a booking request

| Field | Details |
|---|---|
| Type | Normal (booking creation) |
| Input | AC Repair (S001), provider P0032, valid customer, future date |
| Expected | Booking saved with a unique ID and Pending status |
| Actual | `CREATE True BK-20261207173511-4654 Booking request saved.` |
| Status | **PASS** |

### TL-05 – Persistence after reload

| Field | Details |
|---|---|
| Type | Normal (JSON persistence) |
| Input | Reload `bookings.json` from disk after TL-04 |
| Expected | Record still present with correct service, provider, and Pending status |
| Actual | `PERSISTED 1 ... Pending P0032` |
| Status | **PASS** |

### TL-06 – Duplicate active booking prevention

| Field | Details |
|---|---|
| Type | Edge (duplicate submission) |
| Input | Submit the same booking record again while the first is Pending |
| Expected | Second submission rejected with the existing booking ID |
| Actual | `DUPLICATE False BK-20261207173511-4654 A similar booking request already exists (ID: BK-20261207173511-4654).` |
| Status | **PASS** |

### TL-07 – Cancel a Pending booking

| Field | Details |
|---|---|
| Type | Normal (booking cancellation) |
| Input | `cancel_booking(booking_id)` on the Pending record |
| Expected | Status becomes Cancelled and history is updated |
| Actual | `CANCEL True Booking ... was cancelled.`; stored status `Cancelled` |
| Status | **PASS** |

### TL-08 – Cancel an already cancelled booking

| Field | Details |
|---|---|
| Type | Invalid |
| Input | Cancel the same booking again |
| Expected | Rejected with a clear message |
| Actual | `CANCEL AGAIN False This booking is already cancelled.` |
| Status | **PASS** |

### TL-09 – Cancel a Confirmed booking

| Field | Details |
|---|---|
| Type | Invalid (status protection) |
| Input | Set a booking status to Confirmed, then attempt local cancellation |
| Expected | Rejected because only Pending requests can be cancelled |
| Actual | `CANCEL CONFIRMED False Only Pending booking requests can be cancelled. This booking is 'Confirmed'.` |
| Status | **PASS** |

### TL-10 – Unique booking ID generation

| Field | Details |
|---|---|
| Type | Edge (unique ID) |
| Input | Generate 50 IDs, checking each against the previous list |
| Expected | 50 different IDs |
| Actual | `UNIQUE 50 True`; sample `BK-20261207174602-8276` |
| Status | **PASS** |

### TL-11 – Corrupted bookings JSON recovery

| Field | Details |
|---|---|
| Type | Edge (corrupted JSON) |
| Input | File contains `this is not json`; create a booking |
| Expected | Corrupt file moved aside, new booking saved, no crash |
| Actual | `CORRUPT RECOVERY True BK-20261207173511-7957`; backup `bad_bookings.json.corrupt-20261207173511`; reload count 1 |
| Status | **PASS** |

### TL-12 – Empty and missing JSON files

| Field | Details |
|---|---|
| Type | Edge (empty/missing file) |
| Input | Read an empty file and a non-existent file as a list |
| Expected | Both return an empty list with no error |
| Actual | `EMPTY LOAD ([], '')`; `MISSING LOAD ([], '')` |
| Status | **PASS** |

### TL-13 – Profile save and load

| Field | Details |
|---|---|
| Type | Normal (profile persistence) |
| Input | Save name, phone, email, area, and one address to a temporary customers file; reload |
| Expected | All fields persisted |
| Actual | Save `(True, 'Profile saved.')`; load returned the exact saved values and address list |
| Status | **PASS** |

### TL-14 – Missing CSV file

| Field | Details |
|---|---|
| Type | Edge (missing data file) |
| Input | Point `SERVICES_PATH` to a non-existent file and call `load_data_with_status()` |
| Expected | Return `(None, None, friendly_error)` without crashing |
| Actual | `(None, None, 'Required data file not found: ...does_not_exist.csv')` |
| Status | **PASS** |

### TL-15 – Missing CSV columns

| Field | Details |
|---|---|
| Type | Edge (invalid CSV shape) |
| Input | Check a DataFrame missing columns `b` and `c` |
| Expected | Report missing columns and return False |
| Actual | `MISSING COLUMNS ['b', 'c']`; `Error: test.csv is missing these columns: b`; `VALIDATE False` |
| Status | **PASS** |

### TL-16 – Existing estimates preserved

| Field | Details |
|---|---|
| Type | Normal (regression) |
| Input | `load_estimates(ESTIMATES_PATH)` |
| Expected | Existing 6 estimates still load; original estimate feature works |
| Actual | `ESTIMATES 6 Electricity Bill` |
| Status | **PASS** |

### TL-17 – Rebooking after cancellation

| Field | Details |
|---|---|
| Type | Edge |
| Input | Create a booking with the same details after the previous one was cancelled |
| Expected | Allowed because the earlier request is no longer active |
| Actual | New booking created with a new ID (`True`) |
| Status | **PASS** |

### TL-18 – Provider ranking rules

| Field | Details |
|---|---|
| Type | Normal (ranking) |
| Input | Synthetic providers: unverified rating 4.9/20 yrs (P1); verified 4.1/2 yrs (P2); verified 4.8/5 yrs (P3); verified 4.8/9 yrs (P4) |
| Expected | Verified first, then higher rating, then more experience: P4, P3, P2, P1 |
| Actual | `RANK ORDER ['P4', 'P3', 'P2', 'P1']` |
| Status | **PASS** |

---

## Streamlit UI Tests (`streamlit_app.py`)

### TU-01 – Application startup

| Field | Details |
|---|---|
| Type | Normal |
| Input | `AppTest.from_file("streamlit_app.py").run()` |
| Expected | App loads without exceptions |
| Actual | `initial exceptions 0` |
| Status | **PASS** |

### TU-02 – All 10 pages render

| Field | Details |
|---|---|
| Type | Normal |
| Input | Select Home, All Services, Find a Provider, Book a Service, My Bookings, Booking History, Saved Estimates, My Profile, Help & Support, About Sahulat |
| Expected | Every page opens without exceptions |
| Actual | `ALL PAGES OK True`; each page had 0 exceptions and the sidebar selection matched the page state |
| Status | **PASS** |

### TU-03 – Service filter and Book Now from All Services

| Field | Details |
|---|---|
| Type | Normal |
| Input | Open All Services and click a service Book Now button |
| Expected | Book a Service opens with that service pre-filled |
| Actual | 17 Book Now buttons found; after click, page `Book a Service`, step `1`, draft `{'service_id': 'S011'}`, 0 exceptions |
| Status | **PASS** |

### TU-04 – Provider matching and sorting

| Field | Details |
|---|---|
| Type | Normal |
| Input | Find a Provider: AC Repair + Clifton; submit |
| Expected | Show PKR 2,500–6,000, ranked providers, and Book buttons |
| Actual | 2 matching providers; 2 provider Book buttons; caption `2 matching provider(s), best match first.`; 0 exceptions |
| Status | **PASS** |

### TU-05 – No matching provider on Find a Provider

| Field | Details |
|---|---|
| Type | Edge (no provider match) |
| Input | Find a Provider: Carpenter (S005) + Nazimabad |
| Expected | Clear warning and an option to book without a specific provider |
| Actual | Warning: `No providers in the dataset cover this area for this service (with the selected filters). You can still book this service without choosing a specific provider.` |
| Status | **PASS** |

### TU-06 – Provider Book Now carries provider into booking

| Field | Details |
|---|---|
| Type | Normal (state handoff) |
| Input | On Find a Provider results, click a provider Book button |
| Expected | Book a Service opens with service, area, and provider pre-filled |
| Actual | Page `Book a Service`, step `1`, draft `{'service_id': 'S001', 'area': 'Clifton', 'provider_id': 'P0032'}`; 0 exceptions |
| Status | **PASS** |

### TU-07 – Saved estimate to booking handoff

| Field | Details |
|---|---|
| Type | Normal (regression + new flow) |
| Input | Open Saved Estimates and click a Start Booking button |
| Expected | 6 estimates load and the selected one opens the booking wizard with service, area, and provider |
| Actual | 6 estimate buttons; after click: page `Book a Service`, step `1`, draft `{'service_id': 'S003', 'area': 'Malir', 'provider_id': 'P0139'}`; 0 exceptions |
| Status | **PASS** |

### TU-08 – Home category and quick-book navigation

| Field | Details |
|---|---|
| Type | Normal |
| Input | Click a category Explore button and the Quick Book Service button |
| Expected | Category opens All Services with that filter; Quick Book opens Book a Service |
| Actual | Category buttons 4; after click page `All Services`, 0 exceptions. Quick Book found; after click page `Book a Service`, 0 exceptions |
| Status | **PASS** |

### TU-09 – Full booking request creation

| Field | Details |
|---|---|
| Type | Normal (booking creation, end to end) |
| Input | AC Repair + Clifton → provider Hamza Zaidi (P0032) → name, phone, email, address → future date, 10:00 AM, description, instructions → Confirm |
| Expected | Unique booking ID, Pending status, saved to JSON, confirmation screen |
| Actual | 0 exceptions; saved booking `BK-20261207174642-6640`; status `Pending`; service `AC Repair`; provider `P0032`; area `Clifton`; status history contains Pending |
| Status | **PASS** |

### TU-10 – View and cancel a Pending booking

| Field | Details |
|---|---|
| Type | Normal (booking cancellation) |
| Input | Open My Bookings with the TU-09 booking and click Cancel Pending Request |
| Expected | Booking found, cancel button shown, status becomes Cancelled |
| Actual | My Bookings 0 exceptions; 1 cancel button; after click stored status `Cancelled`; 0 exceptions |
| Status | **PASS** |

### TU-11 – Invalid customer details

| Field | Details |
|---|---|
| Type | Invalid |
| Input | Empty name, phone `12345`, email `bad-email`, one-character address; click Continue |
| Expected | All four field errors shown and the wizard stays on step 3 |
| Actual | Errors: `Please enter your full name.`, `Please enter a valid Pakistani mobile number, for example 03001234567.`, `Please enter a valid email address or leave it empty.`, `Please enter a complete home address.`; step stayed `3` |
| Status | **PASS** |

### TU-12 – Empty problem description

| Field | Details |
|---|---|
| Type | Invalid |
| Input | On step 4, leave description empty and click Continue |
| Expected | Error shown and wizard stays on step 4 |
| Actual | Error `Please describe the problem in a few words.`; step `4` |
| Status | **PASS** |

### TU-13 – Past appointment date

| Field | Details |
|---|---|
| Type | Invalid |
| Input | Function check with `2000-01-01`; UI date input uses `min_value=today` |
| Expected | Past date rejected |
| Actual | `is_today_or_future("2000-01-01")` returned `False`; the UI date picker cannot select a date before today |
| Status | **PASS** |

### TU-14 – Booking with no matching provider

| Field | Details |
|---|---|
| Type | Edge (no provider match booking) |
| Input | Carpenter (S005) + Nazimabad, continue without a provider, complete the wizard |
| Expected | Warning shown, only `No specific provider` available, saved record has provider null |
| Actual | Warning shown; provider options `['No specific provider']`; saved 1 record; provider `None`; status `Pending`; 0 exceptions |
| Status | **PASS** |

### TU-15 – Profile save

| Field | Details |
|---|---|
| Type | Normal (profile persistence) |
| Input | Save name `Hira Malik`, phone `03011234567`, email `hira@example.com`, area `Clifton` |
| Expected | Profile written to temporary customers JSON and success message shown |
| Actual | Stored `{'full_name': 'Hira Malik', 'phone': '03011234567', 'email': 'hira@example.com', 'default_area': 'Clifton', 'addresses': []}`; success `Profile saved.` |
| Status | **PASS** |

### TU-16 – Add and remove saved address

| Field | Details |
|---|---|
| Type | Normal |
| Input | Add `Flat 3, Sea View Apartments, Clifton`, then remove it |
| Expected | Address appears after adding and disappears after removing |
| Actual | After add: `['Flat 3, Sea View Apartments, Clifton']`; after remove: `[]` |
| Status | **PASS** |

### TU-17 – Invalid profile phone

| Field | Details |
|---|---|
| Type | Invalid |
| Input | Save profile with phone `999` |
| Expected | Validation error shown |
| Actual | Error: `Phone number must be a valid Pakistani mobile number or empty.` |
| Status | **PASS** |

### TU-18 – Corrupted bookings file in the UI

| Field | Details |
|---|---|
| Type | Edge (corrupted JSON) |
| Input | `bookings.json` contains `not json`; open My Bookings |
| Expected | App shows a readable error and does not crash |
| Actual | 0 exceptions; error `corrupt_bookings.json contains invalid JSON.` |
| Status | **PASS** |

### TU-19 – Booking History display

| Field | Details |
|---|---|
| Type | Normal |
| Input | Seed one Completed booking and open Booking History |
| Expected | One history row is displayed |
| Actual | 0 exceptions; 1 dataframe; 1 history row |
| Status | **PASS** |

### TU-20 – Real Streamlit server startup

| Field | Details |
|---|---|
| Type | Normal (deployment smoke test) |
| Input | `python -m streamlit run streamlit_app.py --server.headless=true --server.port=8511` |
| Expected | Health endpoint returns HTTP 200 |
| Actual | `STREAMLIT HEALTH OK: ok`; server stopped cleanly afterwards |
| Status | **PASS** |

### TU-21 – Remaining navigation and wizard buttons

| Field | Details |
|---|---|
| Type | Normal (button coverage) |
| Input | Find a Provider no-match “Book this service without a provider”; Book step 2 Back; Start a new request; Home search result Book Now |
| Expected | Each button performs its action and opens/reset the correct page or step |
| Actual | No-match button opened Book a Service step 1 with `{'service_id': 'S005', 'area': 'Nazimabad'}`; Back returned to step 1; Start new request reset to step 1 with empty draft; Home search Book opened Book a Service with `{'service_id': 'S001'}`. All had 0 exceptions |
| Status | **PASS** |

---

## CLI Regression Tests (`app.py`)

### TC-01 – CLI startup and exit

| Field | Details |
|---|---|
| Type | Normal |
| Input | `3` (Exit) |
| Expected | Menu displayed and clean exit |
| Actual | Menu displayed; `Goodbye!` |
| Status | **PASS** |

### TC-02 – CLI view existing estimates

| Field | Details |
|---|---|
| Type | Normal (regression) |
| Input | `2` (View saved estimates), then `3` (Exit) |
| Expected | Existing 6 estimates displayed, then clean exit |
| Actual | `Saved estimates (6):` with all 6 records; then `Goodbye!` |
| Status | **PASS** |

---

## Summary

| Category | Tests | Passed |
|---|---|---|
| Core logic (`app.py`) | 18 | 18 |
| Streamlit UI (`streamlit_app.py`) | 21 | 21 |
| CLI regression | 2 | 2 |
| **Total** | **41** | **41** |

**41 of 41 tests passed.**

## Notes

- Booking IDs are time-based and change on every run. The IDs quoted above are the actual IDs from the recorded test runs.
- Booking and profile tests used temporary JSON files. The project's real `bookings.json` and `customers.json` were not filled with test data.
- The real `saved/estimates.json` was not modified during testing.
- Confirmed/Completed status changes are intentionally not exposed to customers, so cancellation tests use status protection checks to prove only Pending requests can be cancelled.
