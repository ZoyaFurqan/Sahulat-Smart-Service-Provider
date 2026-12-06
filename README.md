# Sahulat Smart Booking Assistant

**FemHack 2026 Project**

Sahulat is a beginner-friendly booking assistant for home, health, education, and bill-payment services in Karachi. A user picks a service and an area, sees the real price range, finds providers who cover that area, and saves an estimate for later.

This project now has **two versions** that use the same data and the same business logic:
- **CLI version** (`app.py`) - runs in the terminal (text menu).
- **Streamlit version** (`streamlit_app.py`) - runs in a web browser with a simple graphical interface.

---

## Problem Statement

Finding a reliable service provider in Karachi is difficult. Information is scattered, prices are unclear, and people often do not know which providers actually serve their area. This leads to wasted time, phone calls, and uncertainty about fair pricing.

## Proposed Solution

Sahulat brings the information together in one simple assistant:

- It reads a list of services and their price ranges from `data/services.csv`.
- It reads a list of providers, their service, rating, experience, verification status, and the Karachi areas they cover from `data/providers.csv`.
- The user selects a service and an area, and Sahulat shows matching providers, ranked fairly.
- The real minimum and maximum price for the selected service is displayed.
- The user can save the estimate (with a chosen provider or without one) to `saved/estimates.json` and view it later.

The assistant never invents prices, providers, ratings, or availability. It only presents data that exists in the CSV files.

## Features

- Browse all services grouped by category.
- Select a service (by number/ID in CLI, by dropdown in Streamlit).
- Select a Karachi area (by number/name in CLI, by dropdown in Streamlit).
- Area matching is case-insensitive (for example, `clifton` matches `Clifton`).
- Match providers by `service_id` and by the areas they serve.
- Rank providers using clear rules:
  1. Verified providers first
  2. Higher average rating next
  3. More years of experience next
  4. `provider_id` as a stable final tie-breaker
- Show the service's real minimum and maximum price in PKR.
- Save an estimate with the user's preferred provider.
- Save an estimate without a provider when the user chooses.
- Save a price-only estimate when no provider matches the area.
- View all previously saved estimates.
- Handle invalid/missing data cases without crashing (missing CSV, missing columns, empty/corrupted JSON).
- Never claim that a provider is currently available; the app only shows area coverage.

### CLI version (terminal)
- Menu-driven interface (`1. Find a service provider`, `2. View saved estimates`, `3. Exit`).
- Accepts service number or service ID, and area number or area name.
- Lets you type `b` to go back and `none` to save without a provider.

### Streamlit version (web browser)
- Sahulat-branded page with a green/blue theme.
- Dropdowns for service and Karachi area.
- "Find Providers" button shows the real PKR price range and matching provider cards.
- Provider cards show name, provider ID, rating, experience, and verification status.
- Lets you save an estimate with a selected provider or without selecting a provider.
- Shows a clear message when no provider matches the selected area.
- "Saved Estimates" section displays records from `saved/estimates.json`.
- Uses Streamlit session state to prevent duplicate saves when the page reruns.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python 3 | Main programming language |
| Pandas | Reading and filtering the CSV files |
| JSON (`json` module) | Saving and loading estimates |
| Streamlit | Web interface for the browser version |
| Mermaid | Flowchart documentation |
| OpenCode | AI coding assistant used during development |

## Project Folder Structure

```text
Sahulat_Project/
??? app.py                 # Original CLI (terminal) application; also contains reusable business logic
??? streamlit_app.py       # Streamlit web interface (imports and reuses functions from app.py)
??? requirements.txt       # Python dependencies (pandas, streamlit)
??? README.md              # Project documentation
??? flowchart.md           # Mermaid flowcharts (CLI + Streamlit)
??? test_cases.md          # Test cases and actual results
??? data/
?   ??? services.csv       # 17 services with categories and price ranges
?   ??? providers.csv      # 180 providers with areas, ratings, experience
??? saved/
    ??? estimates.json     # Saved estimates (created/updated by the app)
```

### What each main file does
- `app.py`: The original terminal app. It also holds the core functions used by both versions (loading/cleaning data, area list, provider matching, ranking, estimate creation, JSON save/load).
- `streamlit_app.py`: The web version. It does **not** copy the business logic; it imports the existing functions from `app.py`.
- `data/services.csv`: Real service data (service id, category, name, min/max price in PKR).
- `data/providers.csv`: Real provider data (provider id, name, service, areas served, rating, experience, verified).
- `saved/estimates.json`: Where saved estimates are stored. Created/updated when you save an estimate.

## Installation Instructions

1. Make sure Python 3 is installed. Check with:

   ```bash
   python --version
   ```

2. Open a terminal in the `Sahulat_Project` folder.

3. (Recommended) Install the required dependencies:

   ```bash
   pip install -r requirements.txt
   ```

   `requirements.txt` contains:

   ```text
   pandas>=2.0.0
   streamlit>=1.30.0
   ```

## How to Run the Application

### Run the CLI (terminal) version

From the `Sahulat_Project` folder, run:

```bash
python app.py
```

You will see a menu:

```text
========= SAHULAT =========
1. Find a service provider
2. View saved estimates
3. Exit
```

- Choose `1` to find a provider and save an estimate.
- Choose `2` to view saved estimates.
- Choose `3` to exit.
- At most prompts you can type `b` to go back. When choosing a provider you can type `none` to save the estimate without a provider.

### Run the Streamlit (web) version

From the `Sahulat_Project` folder, run:

```bash
streamlit run streamlit_app.py
```

Streamlit will start a local web server and open the app in your browser (usually at `http://localhost:8501`).

In the web app:
1. Pick a service and a Karachi area.
2. Click **Find Providers**.
3. Review the real price range and matching provider cards.
4. Choose a provider (or keep "Save without selecting a provider") and click **Save Estimate**.
5. Scroll down to **Saved Estimates** to see saved records.

## How the Application Works

The two interfaces are different, but the important logic is shared.

### Shared business logic (in `app.py`)
1. **Load the data** - `load_data()` reads `data/services.csv` and `data/providers.csv` with Pandas.
2. **Validate the columns** - `validate_columns()` checks required columns.
3. **Clean the data** - `clean_data()` converts prices/ratings/experience/verified to proper types.
4. **Build area list** - `get_area_list()` splits `areas_served` on `;` and collects unique areas.
5. **Match providers** - `find_matching_providers()` filters by `service_id` and area (`provider_serves_area()` is case-insensitive).
6. **Rank providers** - `rank_providers()` sorts by verified, rating, experience, then `provider_id`.
7. **Build/save/load estimates** - `build_estimate_record()` creates a record from real data, `save_estimate()` appends it to `saved/estimates.json`, `load_estimates()` reads it safely.

### CLI flow
The CLI (`main()` in `app.py`) shows menus, takes typed input, calls the shared functions above, prints results, and saves estimates.

### Streamlit flow
`streamlit_app.py` displays dropdowns/buttons, calls the same shared functions from `app.py`, shows results as web UI, and uses `st.session_state` to remember selections and avoid duplicate saves on reruns.

### Data rules respected by the app

- Prices come only from the selected service's `min_price_pkr` and `max_price_pkr`.
- Provider details come only from `providers.csv`.
- No provider-specific price is calculated.
- No provider is described as "available now"; the app only states which areas a provider covers.
- Providers with the same name are distinguished by their unique `provider_id`.

## Limitations

- The app uses local CSV/JSON files (no database, no login, no online booking).
- Provider "coverage" is based on the CSV data, not live availability or real-time scheduling.
- Prices are shown as the service's min/max range from the data, not a final quote.
- Saving uses a local JSON file (`saved/estimates.json`); there is no multi-user sync.
- Streamlit duplicate-save prevention is session-based (it prevents accidental double-saves during reruns in the same session).
- The app is designed for the included Karachi dataset and expected CSV columns.

## AI Tool Declaration

**AI Tool Used: OpenCode**

OpenCode was used as an AI coding assistant to help plan and implement this project. All code was reviewed, run, and tested during development. The application's logic, data handling, and test results were verified against the actual CSV files in this repository.
