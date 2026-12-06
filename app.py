"""
Sahulat - Karachi Service Provider Finder

This program lets a user:
  1. Browse the services listed in data/services.csv
  2. Pick a service and a Karachi area
  3. See providers (from data/providers.csv) who cover that area
  4. Save an estimate (with or without a chosen provider) to saved/estimates.json
  5. View previously saved estimates

The program only uses data that exists in the CSV files. It never invents
prices, providers, ratings or availability.
"""

import json
import os
from datetime import datetime

import pandas as pd


# File locations (relative to the folder this script is run from).
SERVICES_PATH = os.path.join("data", "services.csv")
PROVIDERS_PATH = os.path.join("data", "providers.csv")
ESTIMATES_PATH = os.path.join("saved", "estimates.json")

# The exact columns we expect in each CSV file.
SERVICE_COLUMNS = [
    "service_id",
    "category",
    "service_name",
    "min_price_pkr",
    "max_price_pkr",
]

PROVIDER_COLUMNS = [
    "provider_id",
    "provider_name",
    "service_id",
    "category",
    "areas_served",
    "rating_avg",
    "years_experience",
    "verified",
    "joined_date",
]


# ---------------------------------------------------------------------------
# Loading and cleaning the data
# ---------------------------------------------------------------------------

def load_data():
    """Load both CSV files into Pandas DataFrames.

    Returns (services_df, providers_df). If a file is missing, empty or
    cannot be read, prints a friendly message and returns (None, None).
    """
    # Check both files exist before trying to open them.
    for path in (SERVICES_PATH, PROVIDERS_PATH):
        if not os.path.exists(path):
            print("Error: required file not found -> {}".format(path))
            return None, None

    try:
        services_df = pd.read_csv(SERVICES_PATH)
        providers_df = pd.read_csv(PROVIDERS_PATH)
    except pd.errors.EmptyDataError:
        print("Error: one of the CSV files is empty.")
        return None, None
    except Exception as error:
        print("Error while reading the CSV files: {}".format(error))
        return None, None

    return services_df, providers_df


def validate_columns(df, required, filename):
    """Make sure a DataFrame contains all the columns we need.

    Returns True if everything is present, otherwise prints the missing
    column names and returns False.
    """
    missing = [column for column in required if column not in df.columns]
    if missing:
        print("Error: {} is missing these columns: {}".format(
            filename, ", ".join(missing)))
        return False
    return True


def clean_data(services_df, providers_df):
    """Convert text columns into the correct numeric/boolean types.

    CSV files store everything as text. We turn prices and years into whole
    numbers, ratings into decimals, and "True"/"False" into real booleans.
    """
    # Work on copies so we do not change the caller's DataFrames unexpectedly.
    services_df = services_df.copy()
    providers_df = providers_df.copy()

    # Convert price columns to numbers.
    services_df["min_price_pkr"] = pd.to_numeric(
        services_df["min_price_pkr"], errors="coerce")
    services_df["max_price_pkr"] = pd.to_numeric(
        services_df["max_price_pkr"], errors="coerce")

    # Convert provider numeric columns.
    providers_df["rating_avg"] = pd.to_numeric(
        providers_df["rating_avg"], errors="coerce")
    providers_df["years_experience"] = pd.to_numeric(
        providers_df["years_experience"], errors="coerce")

    # Convert the "verified" text column ("True"/"False") into real booleans.
    providers_df["verified"] = (
        providers_df["verified"].astype(str).str.strip().str.lower() == "true"
    )

    # Drop any rows where a numeric value could not be read.
    services_df = services_df.dropna(
        subset=["min_price_pkr", "max_price_pkr"])
    providers_df = providers_df.dropna(
        subset=["rating_avg", "years_experience"])

    # Now that the values are valid, store them as whole numbers.
    services_df["min_price_pkr"] = services_df["min_price_pkr"].astype(int)
    services_df["max_price_pkr"] = services_df["max_price_pkr"].astype(int)
    providers_df["years_experience"] = providers_df["years_experience"].astype(int)

    return services_df, providers_df


# ---------------------------------------------------------------------------
# Showing and choosing a service
# ---------------------------------------------------------------------------

def show_all_services(services_df):
    """Print all services grouped by category with their price ranges.

    Returns the sorted DataFrame so the numbers shown on screen match the
    numbers the user can type in choose_service().
    """
    ordered = services_df.sort_values(
        ["category", "service_id"]).reset_index(drop=True)

    print("\nAvailable services:")
    current_category = None
    for index, row in ordered.iterrows():
        # Print a category heading whenever the category changes.
        if row["category"] != current_category:
            current_category = row["category"]
            print("\n  [{}]".format(current_category))
        print("  {}. {}  {}  (PKR {:,} - {:,})".format(
            index + 1,
            row["service_id"],
            row["service_name"],
            int(row["min_price_pkr"]),
            int(row["max_price_pkr"]),
        ))

    return ordered


def choose_service(ordered_services):
    """Ask the user to pick a service by number or service ID.

    Returns the chosen row, or None if the user types 'b' to go back.
    """
    total = len(ordered_services)

    while True:
        choice = input(
            "\nEnter service number or ID (or 'b' to go back): ").strip()

        if choice.lower() == "b":
            return None

        # Option 1: the user typed a number from the printed list.
        if choice.isdigit():
            number = int(choice)
            if 1 <= number <= total:
                return ordered_services.iloc[number - 1]
            print("Please enter a number between 1 and {}.".format(total))
            continue

        # Option 2: the user typed a service ID such as "S001".
        matches = ordered_services[
            ordered_services["service_id"].str.lower() == choice.lower()]
        if not matches.empty:
            return matches.iloc[0]

        print("Service not found. Please try again.")


# ---------------------------------------------------------------------------
# Showing and choosing a Karachi area
# ---------------------------------------------------------------------------

def get_area_list(providers_df):
    """Build a sorted list of every unique area found in areas_served.

    The areas are stored in one cell separated by semicolons, for example:
    "PECHS;Clifton;DHA". We split each cell and collect unique area names.
    """
    areas = set()
    for text in providers_df["areas_served"].astype(str):
        for part in text.split(";"):
            name = part.strip()
            if name:
                areas.add(name)
    return sorted(areas)


def choose_area(areas):
    """Ask the user to pick an area by number or by typing its name.

    Returns the area name, or None if the user types 'b' to go back.
    """
    print("\nKarachi areas served:")
    for index, area in enumerate(areas, start=1):
        print("  {}. {}".format(index, area))

    total = len(areas)
    while True:
        choice = input(
            "Enter area number or name (or 'b' to go back): ").strip()

        if choice.lower() == "b":
            return None

        # Match by the printed number.
        if choice.isdigit():
            number = int(choice)
            if 1 <= number <= total:
                return areas[number - 1]
            print("Please enter a number between 1 and {}.".format(total))
            continue

        # Match by name, ignoring upper/lower case.
        for area in areas:
            if area.lower() == choice.lower():
                return area

        print("Area not found. Please try again.")


# ---------------------------------------------------------------------------
# Matching and ranking providers
# ---------------------------------------------------------------------------

def provider_serves_area(areas_text, area):
    """Return True if the area appears in a provider's semicolon list.

    The comparison ignores upper/lower case, so "clifton" matches "Clifton".
    """
    if not isinstance(areas_text, str):
        return False
    for part in areas_text.split(";"):
        if part.strip().lower() == area.strip().lower():
            return True
    return False


def find_matching_providers(providers_df, service_id, area):
    """Return providers for a service who also serve the chosen area.

    First we filter by service_id, then we check the areas_served text.
    The result may be an empty DataFrame if nobody matches.
    """
    service_matches = providers_df[
        providers_df["service_id"] == service_id]

    # Build a True/False value for each provider's areas_served text.
    area_mask = service_matches["areas_served"].apply(
        lambda text: provider_serves_area(text, area))

    return service_matches[area_mask].copy()


def rank_providers(matches_df):
    """Sort matching providers by the agreed ranking rules.

    Order:
      1. Verified providers first
      2. Higher rating_avg next
      3. More years_experience next
      4. provider_id as a stable final tie-breaker
    """
    if matches_df.empty:
        return matches_df

    ranked = matches_df.sort_values(
        by=["verified", "rating_avg", "years_experience", "provider_id"],
        ascending=[False, False, False, True],
    )
    return ranked.reset_index(drop=True)


# ---------------------------------------------------------------------------
# Displaying prices and providers
# ---------------------------------------------------------------------------

def show_service_prices(service_row):
    """Print the real minimum and maximum price for the chosen service."""
    print("\nEstimated price for {}: PKR {:,} - {:,}".format(
        service_row["service_name"],
        int(service_row["min_price_pkr"]),
        int(service_row["max_price_pkr"]),
    ))


def display_matching_providers(ranked_df):
    """Print the ranked providers, or a clear message when none match."""
    if ranked_df.empty:
        print("\nNo providers cover this area for this service.")
        return

    print("\nMatching providers (best match first):")
    for index, row in ranked_df.iterrows():
        verified_text = "Verified" if bool(row["verified"]) else "Not verified"
        print("  {}. {} ({})".format(
            index + 1, row["provider_name"], row["provider_id"]))
        print("     Rating: {:.2f} | Experience: {} years | {}".format(
            float(row["rating_avg"]),
            int(row["years_experience"]),
            verified_text,
        ))

    # Be honest: this list is about area coverage, not live availability.
    print("\nNote: this shows providers who cover the area, "
          "not live availability.")


def choose_provider_to_save(ranked_df):
    """Ask which matching provider to save with the estimate.

    Returns a tuple (decision, provider_row):
      - ("provider", row) when the user picks a provider
      - ("none", None)    when the user saves without a provider
      - ("cancel", None)  when the user goes back without saving
    """
    total = len(ranked_df)

    while True:
        choice = input(
            "\nChoose a provider number to save, type 'none' to save "
            "without a provider, or 'b' to cancel: ").strip().lower()

        if choice == "b":
            return "cancel", None

        if choice in ("none", ""):
            return "none", None

        if choice.isdigit():
            number = int(choice)
            if 1 <= number <= total:
                return "provider", ranked_df.iloc[number - 1]
            print("Please enter a number between 1 and {}.".format(total))
            continue

        print("Invalid choice. Please try again.")


# ---------------------------------------------------------------------------
# Saving and viewing estimates
# ---------------------------------------------------------------------------

def load_estimates(path):
    """Read saved estimates from JSON.

    Handles a missing file, an empty file, and corrupted JSON by returning
    an empty list so the program never crashes.
    """
    if not os.path.exists(path):
        return []

    try:
        with open(path, "r", encoding="utf-8") as file:
            content = file.read().strip()

        # An empty file simply means no estimates have been saved yet.
        if content == "":
            return []

        data = json.loads(content)
        if isinstance(data, list):
            return data

        print("Warning: estimates file is not a list. Starting fresh.")
        return []
    except json.JSONDecodeError:
        print("Warning: estimates file is corrupted. Starting fresh.")
        return []
    except OSError as error:
        print("Warning: could not read estimates file: {}".format(error))
        return []


def build_estimate_record(service_row, area, provider_row=None):
    """Build one estimate dictionary using only real data from the CSVs.

    If provider_row is None, the saved record stores "provider": null.
    """
    now = datetime.now()

    record = {
        "estimate_id": "EST-" + now.strftime("%Y%m%d%H%M%S%f"),
        "saved_at": now.isoformat(timespec="seconds"),
        "service": {
            "service_id": str(service_row["service_id"]),
            "service_name": str(service_row["service_name"]),
            "category": str(service_row["category"]),
            "min_price_pkr": int(service_row["min_price_pkr"]),
            "max_price_pkr": int(service_row["max_price_pkr"]),
        },
        "area": str(area),
        "provider": None,
    }

    # Only add provider details if the user actually chose one.
    if provider_row is not None:
        record["provider"] = {
            "provider_id": str(provider_row["provider_id"]),
            "provider_name": str(provider_row["provider_name"]),
            "rating_avg": float(provider_row["rating_avg"]),
            "years_experience": int(provider_row["years_experience"]),
            "verified": bool(provider_row["verified"]),
        }

    return record


def save_estimate(path, record):
    """Append one estimate record to the JSON file and save it."""
    estimates = load_estimates(path)
    estimates.append(record)

    # Create the "saved" folder if it does not exist yet.
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)

    try:
        with open(path, "w", encoding="utf-8") as file:
            json.dump(estimates, file, indent=2)
        print("\nEstimate saved to {}".format(path))
        return True
    except OSError as error:
        print("Error: could not save the estimate: {}".format(error))
        return False


def view_saved_estimates(path):
    """Print every saved estimate in a readable format."""
    estimates = load_estimates(path)

    if not estimates:
        print("\nNo saved estimates yet.")
        return

    print("\nSaved estimates ({}):".format(len(estimates)))
    for index, record in enumerate(estimates, start=1):
        service = record.get("service", {})
        provider = record.get("provider")

        print("\n  {}. {} [{}]".format(
            index,
            service.get("service_name", "Unknown service"),
            service.get("service_id", "?"),
        ))
        print("     Area: {}".format(record.get("area", "Unknown")))
        print("     Price: PKR {} - {}".format(
            service.get("min_price_pkr", "?"),
            service.get("max_price_pkr", "?"),
        ))

        if provider:
            verified_text = (
                "Verified" if provider.get("verified") else "Not verified")
            print("     Provider: {} ({}), Rating {}, {} yrs, {}".format(
                provider.get("provider_name"),
                provider.get("provider_id"),
                provider.get("rating_avg"),
                provider.get("years_experience"),
                verified_text,
            ))
        else:
            print("     Provider: none selected")

        print("     Saved: {}".format(record.get("saved_at", "unknown")))


# ---------------------------------------------------------------------------
# Main program loop
# ---------------------------------------------------------------------------

def main():
    """Run the menu-driven application."""
    services_df, providers_df = load_data()
    if services_df is None or providers_df is None:
        return

    # Stop early if either file is missing required columns.
    if not validate_columns(services_df, SERVICE_COLUMNS, SERVICES_PATH):
        return
    if not validate_columns(providers_df, PROVIDER_COLUMNS, PROVIDERS_PATH):
        return

    services_df, providers_df = clean_data(services_df, providers_df)

    while True:
        print("\n========= SAHULAT =========")
        print("1. Find a service provider")
        print("2. View saved estimates")
        print("3. Exit")
        choice = input("Choose an option (1-3): ").strip()

        if choice == "1":
            # Show services and let the user choose one.
            ordered_services = show_all_services(services_df)
            service_row = choose_service(ordered_services)
            if service_row is None:
                continue

            # Let the user choose an area.
            areas = get_area_list(providers_df)
            area = choose_area(areas)
            if area is None:
                continue

            # Show the real price range for the chosen service.
            show_service_prices(service_row)

            # Find and rank providers for this service + area.
            matches = find_matching_providers(
                providers_df, service_row["service_id"], area)
            ranked = rank_providers(matches)
            display_matching_providers(ranked)

            # No providers: offer to save a price-only estimate.
            if ranked.empty:
                answer = input(
                    "\nSave this price estimate without a provider? (y/n): "
                ).strip().lower()
                if answer == "y":
                    record = build_estimate_record(service_row, area, None)
                    save_estimate(ESTIMATES_PATH, record)
                continue

            # Providers found: let the user pick one or save without one.
            decision, provider_row = choose_provider_to_save(ranked)
            if decision == "cancel":
                continue

            record = build_estimate_record(service_row, area, provider_row)
            save_estimate(ESTIMATES_PATH, record)

        elif choice == "2":
            view_saved_estimates(ESTIMATES_PATH)

        elif choice == "3":
            print("Goodbye!")
            break

        else:
            print("Invalid option. Please enter 1, 2, or 3.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nExiting.")
