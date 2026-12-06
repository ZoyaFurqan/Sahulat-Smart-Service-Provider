# Sahulat Smart Booking Assistant ? Flowcharts

This document contains two flowcharts:
1. **Original CLI flowchart** (the existing terminal app logic in `app.py`) - kept as-is.
2. **Streamlit flowchart** (new web UI) - shows how the Streamlit app calls the same Python business logic from `app.py`.

---

## 1) CLI Version Flowchart (original, kept)

This flowchart mirrors the actual logic in `app.py`. It includes service selection, area selection, price estimation, provider matching and ranking, provider selection, JSON saving, viewing saved estimates, invalid-input loops, and the no-provider-match branch.

```mermaid
flowchart TD
    Start([Start]) --> LoadData[Load services.csv and providers.csv]
    LoadData --> DataOK{Files exist and columns valid?}
    DataOK -- No --> ShowError[Show friendly error message]
    ShowError --> End([End])

    DataOK -- Yes --> CleanData[Clean and convert data types]
    CleanData --> MainMenu[Show main menu]

    MainMenu --> MenuChoice{Menu choice}
    MenuChoice -- "1: Find provider" --> ShowServices[Show all services grouped by category]
    MenuChoice -- "2: View saved estimates" --> LoadEstimates[Load estimates.json safely]
    MenuChoice -- "3: Exit" --> End
    MenuChoice -- Invalid --> InvalidMenu[Show invalid option message]
    InvalidMenu --> MainMenu

    ShowServices --> ChooseService{Choose service by number or ID}
    ChooseService -- "b = back" --> MainMenu
    ChooseService -- Invalid --> InvalidService[Show invalid service message]
    InvalidService --> ChooseService
    ChooseService -- Valid --> ShowAreas[Build area list by splitting areas_served on semicolon]

    ShowAreas --> ChooseArea{Choose area by number or name}
    ChooseArea -- "b = back" --> MainMenu
    ChooseArea -- Invalid --> InvalidArea[Show invalid area message]
    InvalidArea --> ChooseArea
    ChooseArea -- Valid --> ShowPrice[Show service min and max price in PKR]

    ShowPrice --> MatchProviders[Match providers by service_id and area, case-insensitive]
    MatchProviders --> RankProviders[Rank: verified first, then rating, then experience]
    RankProviders --> HasMatch{Any matching provider?}

    HasMatch -- No --> NoMatch[Show no providers cover this area message]
    NoMatch --> SavePriceOnly{Save price-only estimate? y/n}
    SavePriceOnly -- Yes --> BuildNoProvider[Build record with provider = null]
    SavePriceOnly -- No --> MainMenu

    HasMatch -- Yes --> DisplayProviders[Display ranked providers with rating, experience, verification]
    DisplayProviders --> ChooseProvider{Choose provider}
    ChooseProvider -- "b = cancel" --> MainMenu
    ChooseProvider -- Invalid --> InvalidProvider[Show invalid provider message]
    InvalidProvider --> ChooseProvider
    ChooseProvider -- "none" --> BuildNoProvider
    ChooseProvider -- Provider number --> BuildWithProvider[Build record with chosen provider]

    BuildNoProvider --> SaveJSON[Append record to saved/estimates.json]
    BuildWithProvider --> SaveJSON
    SaveJSON --> SaveResult{Save successful?}
    SaveResult -- Yes --> SavedMessage[Show estimate saved message]
    SaveResult -- No --> SaveError[Show save error message]
    SavedMessage --> MainMenu
    SaveError --> MainMenu

    LoadEstimates --> EstimatesEmpty{Any saved estimates?}
    EstimatesEmpty -- No --> NoEstimates[Show no saved estimates message]
    EstimatesEmpty -- Yes --> ShowEstimates[Print each saved estimate]
    NoEstimates --> MainMenu
    ShowEstimates --> MainMenu
```

### Notes on error handling (CLI)

- `load_data()` stops safely if either CSV file is missing, empty, or cannot be read.
- `validate_columns()` stops safely if required columns are missing.
- `load_estimates()` returns an empty list when `estimates.json` is missing, empty, corrupted, or not a list. This covers both **viewing** and **saving** because `save_estimate()` calls `load_estimates()` first.
- Invalid input at the menu, service, area, or provider prompts does not crash the app; the user is asked again.
- When no provider matches, the user can still save a price-only estimate with `"provider": null`.

---

## 2) Streamlit Version Flowchart (new)

This flowchart shows the web UI flow in `streamlit_app.py`. The important point: **Streamlit handles the UI, but it calls the existing business logic functions from `app.py`** (no duplicated matching/ranking/save logic).

```mermaid
flowchart TD
    SStart([User opens Streamlit app]) --> UI[Streamlit UI: show Sahulat header and note\nno live availability]
    UI --> Load[Call app.py: load_data()]
    Load --> Valid{Data loaded and columns valid?\nvalidate_columns()}
    Valid -- No --> Err[Show st.error and stop]
    Valid -- Yes --> Clean[Call app.py: clean_data()]
    Clean --> Areas[Call app.py: get_area_list(providers_df)]
    Areas --> Controls[Show dropdowns: service + Karachi area]

    Controls --> Find{User clicks Find Providers?}
    Find -- No --> SavedSection[Show Saved Estimates section]
    Find -- Yes --> State[Store selection in st.session_state]
    State --> Price[Show real min/max price from selected service row]
    Price --> Match[Call app.py: find_matching_providers()]
    Match --> Rank[Call app.py: rank_providers()]
    Rank --> HasMatch{Any matching provider?}

    HasMatch -- No --> NoMatchMsg[Show no-provider message]
    NoMatchMsg --> SaveNoProvBtn{Click Save Estimate Without Provider?}
    SaveNoProvBtn -- Yes --> Dup1{Same selection already saved in session?}
    Dup1 -- Yes --> Already1[Show 'already saved' message]
    Dup1 -- No --> Build1[Call app.py: build_estimate_record(service, area, None)]
    Build1 --> Save1[Call app.py: save_estimate(ESTIMATES_PATH, record)]
    Save1 --> Msg1[Show success/error message]

    HasMatch -- Yes --> Cards[Display provider cards\nname, ID, rating, experience, verified]
    Cards --> Pick[User picks provider or 'Save without selecting a provider']
    Pick --> SaveBtn{Click Save Estimate?}
    SaveBtn -- Yes --> Dup2{Same selection already saved in session?}
    Dup2 -- Yes --> Already2[Show 'already saved' message]
    Dup2 -- No --> Build2[Call app.py: build_estimate_record(service, area, provider_row or None)]
    Build2 --> Save2[Call app.py: save_estimate(ESTIMATES_PATH, record)]
    Save2 --> Msg2[Show success/error message]

    Msg1 --> SavedSection
    Msg2 --> SavedSection
    Already1 --> SavedSection
    Already2 --> SavedSection
    SaveNoProvBtn -- No --> SavedSection
    SaveBtn -- No --> SavedSection

    SavedSection --> LoadSaved[Call app.py: load_estimates(ESTIMATES_PATH)]
    LoadSaved --> ShowSaved[Display saved estimate records in expanders]
    ShowSaved --> Rerun([Streamlit reruns script on next user action])
```

### How Streamlit uses `app.py` (shared business logic)

`streamlit_app.py` imports and calls these existing functions/constants from `app.py`:

- `load_data()`, `validate_columns()`, `clean_data()` - load and prepare CSV data
- `get_area_list()` - build Karachi area dropdown values
- `find_matching_providers()`, `rank_providers()` - match and rank providers (same rules as CLI)
- `build_estimate_record()` - create the estimate record from real data
- `save_estimate()`, `load_estimates()` - write/read `saved/estimates.json`
- `ESTIMATES_PATH`, `SERVICE_COLUMNS`, `PROVIDER_COLUMNS` - same paths/expected columns

This means the web UI is new, but the core booking/estimate logic stays consistent with the original CLI app.
