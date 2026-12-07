# Sahulat – Smart Service Provider

**Your Home Services, Just a Click Away.**

Sahulat is a prototype home-service booking request platform for Karachi. It began as a provider finder and has been upgraded into a complete, professional Streamlit application with a booking workflow, booking management, saved estimates, and a local customer profile.

The project keeps the original CLI application (`app.py`) and the original estimate feature. Both the CLI and the web app share the same business logic and the same CSV datasets.

---

## Project Overview

The application reads real project data from:

- `data/services.csv` – 17 services in 4 categories with PKR price ranges.
- `data/providers.csv` – 180 providers with service, Karachi areas served, rating, experience, and verification status.

A customer can browse services, find providers who cover their area, save an estimate, and send a complete booking request. Booking requests are stored locally in JSON files. This is a **prototype**: the app does not contact real providers and never claims that a provider has confirmed an appointment or is currently available.

## Features

### Pages and navigation

The Streamlit app has a professional sidebar with 10 working pages:

1. **Home** – hero section, live search, metrics, categories, popular services, featured verified providers, “How Sahulat works”, “Why choose Sahulat”, and quick booking.
2. **All Services** – all services with search, category filter, price ranges, provider counts, and Book Now buttons.
3. **Find a Provider** – service + Karachi area matching, verified-only filter, sorting by best match / rating / experience, detailed provider cards, and Book Now.
4. **Book a Service** – a five-step request wizard plus a confirmation screen.
5. **My Bookings** – search by booking ID, filter by status, view details, and cancel Pending requests locally.
6. **Booking History** – compact history of confirmed, completed, and cancelled bookings with filters.
7. **Saved Estimates** – preserves the original `saved/estimates.json` feature and can start a booking from an estimate.
8. **My Profile** – local profile and saved addresses stored in `saved/customers.json`.
9. **Help & Support** – FAQs, booking and cancellation help, verification and pricing explanations, and an honest note that no real support contact is included.
10. **About Sahulat** – project scope, what is real, limitations, technologies, and AI declaration.

### Booking workflow

1. Choose a service and Karachi area.
2. Choose a matching provider (or continue without a specific provider).
3. Enter full name, contact number, optional email, area, and complete home address.
4. Choose an appointment date (past dates are blocked), preferred time, problem description, and optional instructions.
5. Review the full booking summary and estimated PKR price range.
6. Confirm to create a unique booking ID and save the request with status **Pending**.

Booking statuses are **Pending**, **Confirmed**, **Completed**, and **Cancelled**. Only local cancellation of Pending requests is implemented. The app does not let a customer mark a booking Confirmed or Completed because that would require a real provider system.

### Data and safety features

- Real service, provider, rating, experience, verification, area, and price data only.
- No invented providers or fake ratings.
- Case-insensitive Karachi area matching.
- Provider ranking: verified first, then rating, then experience, then `provider_id`.
- Safe JSON reading and atomic writing.
- Missing, empty, wrong-shaped, and corrupted JSON are handled without crashing.
- Corrupted booking/profile files are moved aside before a fresh file is created.
- Duplicate active booking requests are detected by contact, service, provider, date, and time.
- Required-field, phone-number, email, and appointment-date validation.
- Deployment-safe paths based on the project folder (not the current working directory).

## Technologies

| Technology | Purpose |
|---|---|
| Python 3 | Main language |
| Pandas | Reading, cleaning, filtering, and ranking CSV data |
| Streamlit | Multi-page web interface |
| CSV | Service and provider datasets |
| JSON | Local estimates, bookings, and profile storage |
| Mermaid | Flowchart documentation |

No database, paid API, authentication service, or external web service is used.

## Project Structure

```text
Sahulat_Project/
├── app.py                  # Shared business logic + original CLI application
├── streamlit_app.py        # Complete Streamlit web application (10 pages)
├── requirements.txt        # Python dependencies
├── README.md               # Project documentation
├── flowchart.md            # Mermaid flowcharts for the complete workflow
├── test_cases.md           # Test cases with actual results
├── data/
│   ├── services.csv        # 17 services, categories, PKR price ranges
│   └── providers.csv       # 180 providers, areas, ratings, experience
└── saved/
    ├── estimates.json      # Existing saved estimates (preserved)
    ├── bookings.json       # Booking requests (created automatically)
    └── customers.json      # Local prototype profile (created automatically)
```

### Responsibilities

- **`app.py`** contains the reusable logic used by both interfaces: loading/validating/cleaning data, building the Karachi area list, matching and ranking providers, building/saving/loading estimates, booking creation and cancellation, profile storage, input validation, and safe JSON helpers. It also keeps the original CLI menu working.
- **`streamlit_app.py`** contains only the web interface, styling, page navigation, and form workflow. It imports the shared logic from `app.py` instead of duplicating it.

## Installation

1. Make sure Python 3 is installed:

   ```bash
   python --version
   ```

2. Open a terminal in the `Sahulat_Project` folder.

3. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

   `requirements.txt` contains:

   ```text
   pandas>=2.0.0
   streamlit>=1.68.0
   ```

## How to Run

### Streamlit web application (recommended)

From the project folder:

```bash
streamlit run streamlit_app.py
```

Streamlit opens the app in a browser, usually at `http://localhost:8501`.

Suggested demonstration path:

1. Open **Home** and use the search or a **Book now** button.
2. Visit **Find a Provider**, choose AC Repair and Clifton, and inspect ranked providers.
3. Use **Book a Service** to complete all five steps and see the confirmation screen.
4. Open **My Bookings** and cancel the Pending request.
5. Open **Saved Estimates** and start a booking from an existing estimate.
6. Open **My Profile** and save a phone number and address.
7. Open **Help & Support** and **About Sahulat** to explain the prototype honestly.

### Original CLI application

The CLI still works from the project folder:

```bash
python app.py
```

Menu options:

```text
========= SAHULAT =========
1. Find a service provider
2. View saved estimates
3. Exit
```

The CLI preserves the original provider-finding and estimate-saving behaviour. It does not include the new booking wizard; the booking workflow is implemented in the Streamlit web application.

## Booking Workflow Details

1. **Service and area** – selected from `services.csv` and the areas derived from `providers.csv`.
2. **Provider** – matched by `service_id` and area. If no provider matches, the request can still continue without a specific provider.
3. **Customer details** – name, Pakistani mobile number, optional email, area, and home address. Required fields are validated.
4. **Appointment** – date cannot be in the past; a preferred time slot and problem description are required.
5. **Summary** – shows customer, service, provider, area, address, appointment date/time, estimated price range, and the initial Pending status.
6. **Confirmation** – generates a unique ID such as `BK-20261207174642-6640`, saves the request to `saved/bookings.json`, and clearly states that the request is awaiting confirmation and has not been confirmed by a real provider.

## Data Storage

- `saved/estimates.json` – existing estimate records, preserved.
- `saved/bookings.json` – booking requests. Created automatically as an empty list.
- `saved/customers.json` – local prototype profile. Created automatically with empty defaults.

All files use relative paths based on the project folder. JSON writes use a temporary file and an atomic replace so a failed write does not leave a half-written file.

**Important deployment note:** On Streamlit Community Cloud, local files may be reset when the app restarts or is redeployed. Persistent storage must be configured separately if bookings or profiles need to survive redeployments.

## Known Limitations

- This is a prototype. No real provider is contacted, and no appointment is truly confirmed.
- Confirmed/Completed statuses exist in the data model but cannot be set from the customer UI, because that requires a real provider system.
- There is no login or authentication. The profile is a local record only.
- Storage is local JSON, not a shared multi-user database.
- Provider availability is not live; the app shows area coverage from `providers.csv`.
- Prices are estimated ranges from `services.csv`, not a final quote.
- `services.csv` has no description column, so no service descriptions are invented.
- Duplicate prevention applies to active (non-cancelled) requests with the same contact, service, provider, date, and time.
- The app is designed for the included Karachi dataset and the expected CSV columns.

## Testing

Testing was performed against the real CSV files and temporary JSON storage. Results are recorded in `test_cases.md`, including application startup, all 10 pages, service/provider matching, sorting, full booking creation, unique IDs, persistence, cancellation, invalid phone numbers, empty descriptions, past dates, no-provider matching, missing CSV files, empty/corrupt JSON, profile storage, and existing estimates. A real Streamlit server health check also passed.

## AI Tool Declaration

**AI Tool Used: OpenCode**

OpenCode was used as an AI coding assistant to inspect the existing project, plan the upgrade, implement the new interface and booking workflow, and help prepare documentation. The application was run and tested during development. All test results recorded in `test_cases.md` come from actual executions against the project files, not from assumptions.
