"""
Sahulat - Smart Service Provider

This file holds the shared business logic used by both the original CLI and
the Streamlit web application, plus the original terminal menu.

Shared logic:
  1. Load, validate and clean the CSV datasets.
  2. Build the Karachi area list.
  3. Match and rank providers by service, area, verification, rating and
     experience.
  4. Build, save and load estimates in saved/estimates.json.
  5. Validate input and create/cancel booking requests in saved/bookings.json.
  6. Save and load a local prototype profile in saved/customers.json.

The application only uses data that exists in the CSV files. It never invents
prices, providers, ratings or availability. Booking requests start as
Pending and are not confirmed by real providers in this prototype.
"""

import json
import os
import random
import re
import string
from datetime import date, datetime

import pandas as pd


# File locations are built from the folder that contains this file, so the
# application works no matter which directory it is launched from (this is
# important for Streamlit Community Cloud and other deployments).
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
SAVED_DIR = os.path.join(BASE_DIR, "saved")

SERVICES_PATH = os.path.join(DATA_DIR, "services.csv")
PROVIDERS_PATH = os.path.join(DATA_DIR, "providers.csv")
ESTIMATES_PATH = os.path.join(SAVED_DIR, "estimates.json")
BOOKINGS_PATH = os.path.join(SAVED_DIR, "bookings.json")
CUSTOMERS_PATH = os.path.join(SAVED_DIR, "customers.json")

# Booking statuses used by the prototype. Only local cancellation is allowed.
BOOKING_STATUSES = ("Pending", "Confirmed", "Completed", "Cancelled")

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

def load_data_with_status():
    """Load both CSV files and also return a friendly error message.

    Returns (services_df, providers_df, error_message). When everything is
    fine, error_message is an empty string. This version is used by the web
    app so it can show the problem without printing to the terminal.
    """
    # Check both files exist before trying to open them.
    for path in (SERVICES_PATH, PROVIDERS_PATH):
        if not os.path.exists(path):
            return None, None, (
                "Required data file not found: {}".format(path))

    try:
        services_df = pd.read_csv(SERVICES_PATH)
        providers_df = pd.read_csv(PROVIDERS_PATH)
    except pd.errors.EmptyDataError:
        return None, None, "One of the CSV data files is empty."
    except Exception as error:
        return None, None, (
            "Could not read the CSV data files: {}".format(error))

    return services_df, providers_df, ""


def load_data():
    """Load both CSV files into Pandas DataFrames.

    Returns (services_df, providers_df). If a file is missing, empty or
    cannot be read, prints a friendly message and returns (None, None).
    """
    services_df, providers_df, error = load_data_with_status()
    if error:
        print("Error: {}".format(error))
        return None, None
    return services_df, providers_df


def missing_columns(df, required):
    """Return the required columns that are not present in the DataFrame."""
    return [column for column in required if column not in df.columns]


def validate_columns(df, required, filename):
    """Make sure a DataFrame contains all the columns we need.

    Returns True if everything is present, otherwise prints the missing
    column names and returns False.
    """
    missing = missing_columns(df, required)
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

def ensure_parent_folder(path):
    """Create the folder that will hold a file, if it does not exist."""
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)


def read_json_file(path, expected_type):
    """Safely read a JSON file.

    Returns (data, error_message). Missing or empty files return an empty
    value of expected_type with no error. Corrupted or wrong-shaped JSON
    returns an empty value plus a readable error message, so callers can
    handle it without crashing.
    """
    if not os.path.exists(path):
        return expected_type(), ""

    try:
        with open(path, "r", encoding="utf-8") as file:
            content = file.read().strip()
    except OSError as error:
        return expected_type(), (
            "Could not read {}: {}".format(os.path.basename(path), error))

    # An empty file simply means nothing has been saved yet.
    if content == "":
        return expected_type(), ""

    try:
        data = json.loads(content)
    except json.JSONDecodeError:
        return expected_type(), (
            "{} contains invalid JSON.".format(os.path.basename(path)))

    if not isinstance(data, expected_type):
        return expected_type(), (
            "{} does not contain the expected data format.".format(
                os.path.basename(path)))

    return data, ""


def write_json_file(path, data):
    """Write JSON safely using a temporary file and an atomic replace.

    Returns (success, error_message). The temporary file is written first so
    a crash or permission problem cannot leave a half-written file behind.
    """
    try:
        ensure_parent_folder(path)
        temp_path = "{}.tmp".format(path)
        with open(temp_path, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2, ensure_ascii=False)
        os.replace(temp_path, path)
        return True, ""
    except OSError as error:
        return False, "Could not save {}: {}".format(
            os.path.basename(path), error)


def load_estimates(path):
    """Read saved estimates from JSON.

    Handles a missing file, an empty file, and corrupted JSON by returning
    an empty list so the program never crashes.
    """
    data, error = read_json_file(path, list)
    if error:
        print("Warning: {} Starting fresh.".format(error))
    return data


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
    estimates, error = read_json_file(path, list)
    if error:
        print("Warning: {} Starting fresh.".format(error))
        estimates = []
    estimates.append(record)

    saved, save_error = write_json_file(path, estimates)
    if saved:
        print("\nEstimate saved to {}".format(path))
        return True

    print("Error: could not save the estimate: {}".format(save_error))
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
# Input validation helpers (used by the web booking forms)
# ---------------------------------------------------------------------------

def normalize_phone(phone):
    """Keep only the digits of a phone number, so formats can be compared."""
    return "".join(character for character in str(phone) if character.isdigit())


def is_valid_pakistani_mobile(phone):
    """Check a Pakistani mobile number.

    Accepts formats such as 03001234567, 3001234567, +923001234567 and
    0092 300 1234567. A valid number has 10 subscriber digits starting
    with 3 after the country code / leading zero is removed.
    """
    digits = normalize_phone(phone)
    if not digits:
        return False

    if digits.startswith("0092"):
        digits = digits[4:]
    elif digits.startswith("92"):
        digits = digits[2:]

    if digits.startswith("0"):
        digits = digits[1:]

    return len(digits) == 10 and digits.startswith("3")


def is_valid_email(email):
    """Return True for a reasonably shaped email address, or if it is empty."""
    email = str(email).strip()
    if email == "":
        return True
    return re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email) is not None


def parse_date(date_text):
    """Convert a YYYY-MM-DD string into a date, or return None if invalid."""
    try:
        return datetime.strptime(str(date_text), "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return None


def is_today_or_future(date_text):
    """Return True only for a valid date that is not in the past."""
    parsed = parse_date(date_text)
    if parsed is None:
        return False
    return parsed >= date.today()


# ---------------------------------------------------------------------------
# Finding a service or provider by ID
# ---------------------------------------------------------------------------

def get_service_row(services_df, service_id):
    """Return the matching service row, or None if the ID is unknown."""
    if services_df is None or services_df.empty:
        return None
    matches = services_df[services_df["service_id"] == service_id]
    if matches.empty:
        return None
    return matches.iloc[0]


def get_provider_row(providers_df, provider_id):
    """Return the matching provider row, or None if the ID is unknown."""
    if providers_df is None or providers_df.empty or provider_id is None:
        return None
    matches = providers_df[providers_df["provider_id"] == provider_id]
    if matches.empty:
        return None
    return matches.iloc[0]


# ---------------------------------------------------------------------------
# Booking requests (prototype, stored locally in saved/bookings.json)
# ---------------------------------------------------------------------------

def generate_booking_id(existing_ids=None):
    """Create a unique booking ID such as BK-20261207153012-4821."""
    existing_ids = set(existing_ids or [])
    while True:
        stamp = datetime.now().strftime("%Y%m%d%H%M%S")
        suffix = "".join(random.choice(string.digits) for _ in range(4))
        candidate = "BK-{}-{}".format(stamp, suffix)
        if candidate not in existing_ids:
            return candidate


def build_booking_record(service_row, provider_row, customer, appointment,
                         status="Pending"):
    """Build a booking dictionary using only real project data.

    provider_row may be None when the customer does not pick a provider.
    """
    record = {
        "booking_id": "",
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "status": status,
        "customer": {
            "full_name": str(customer.get("full_name", "")).strip(),
            "contact_number": str(customer.get("contact_number", "")).strip(),
            "email": str(customer.get("email", "")).strip(),
            "area": str(customer.get("area", "")).strip(),
            "address": str(customer.get("address", "")).strip(),
        },
        "service": {
            "service_id": str(service_row["service_id"]),
            "service_name": str(service_row["service_name"]),
            "category": str(service_row["category"]),
            "min_price_pkr": int(service_row["min_price_pkr"]),
            "max_price_pkr": int(service_row["max_price_pkr"]),
        },
        "provider": None,
        "appointment": {
            "date": str(appointment.get("date", "")).strip(),
            "time": str(appointment.get("time", "")).strip(),
            "description": str(appointment.get("description", "")).strip(),
            "instructions": str(appointment.get("instructions", "")).strip(),
        },
        "status_history": [
            {"status": status, "changed_at": datetime.now().isoformat(
                timespec="seconds")},
        ],
    }

    if provider_row is not None:
        record["provider"] = {
            "provider_id": str(provider_row["provider_id"]),
            "provider_name": str(provider_row["provider_name"]),
        }

    return record


def booking_fingerprint(record):
    """Build a comparable key used to spot duplicate booking requests."""
    customer = record.get("customer", {})
    appointment = record.get("appointment", {})
    provider = record.get("provider") or {}
    return "|".join([
        normalize_phone(customer.get("contact_number", "")),
        str(record.get("service", {}).get("service_id", "")),
        str(provider.get("provider_id", "none")),
        str(appointment.get("date", "")),
        str(appointment.get("time", "")),
    ])


def load_bookings(path=None):
    """Read all bookings safely, returning an empty list if unavailable."""
    if path is None:
        path = BOOKINGS_PATH
    data, _error = read_json_file(path, list)
    return [item for item in data if isinstance(item, dict)]


def load_bookings_with_status(path=None):
    """Read bookings and also return any error message for the UI."""
    if path is None:
        path = BOOKINGS_PATH
    data, error = read_json_file(path, list)
    clean = [item for item in data if isinstance(item, dict)]
    return clean, error


def find_duplicate_booking(bookings, record):
    """Return an existing non-cancelled booking with the same key, or None."""
    key = booking_fingerprint(record)
    for booking in bookings:
        if booking.get("status") == "Cancelled":
            continue
        if booking_fingerprint(booking) == key:
            return booking
    return None


def _backup_corrupted_file(path):
    """Move a corrupted file aside so its data is not silently destroyed."""
    stamp = datetime.now().strftime("%Y%m%d%H%M%S")
    backup_path = "{}.corrupt-{}".format(path, stamp)
    try:
        os.replace(path, backup_path)
        return True, backup_path
    except OSError:
        return False, ""


def create_booking(record, path=None):
    """Validate, de-duplicate, assign an ID and save a booking request.

    Returns (success, booking_id, message).
    """
    if path is None:
        path = BOOKINGS_PATH
    bookings, error = read_json_file(path, list)
    if error:
        # Do not silently overwrite a corrupted file: move it aside first.
        backed_up, backup_path = _backup_corrupted_file(path)
        if not backed_up:
            return False, None, (
                "The bookings file is corrupted and could not be backed up. "
                "Please fix or remove saved/bookings.json.")
        bookings = []

    bookings = [item for item in bookings if isinstance(item, dict)]

    duplicate = find_duplicate_booking(bookings, record)
    if duplicate is not None:
        return False, duplicate.get("booking_id"), (
            "A similar booking request already exists "
            "(ID: {}).".format(duplicate.get("booking_id")))

    existing_ids = [item.get("booking_id") for item in bookings]
    booking_id = generate_booking_id(existing_ids)

    new_record = dict(record)
    new_record["booking_id"] = booking_id
    if not new_record.get("created_at"):
        new_record["created_at"] = datetime.now().isoformat(
            timespec="seconds")
    new_record.setdefault("status", "Pending")
    if not new_record.get("status_history"):
        new_record["status_history"] = [{
            "status": new_record["status"],
            "changed_at": new_record["created_at"],
        }]

    bookings.append(new_record)
    saved, save_error = write_json_file(path, bookings)
    if not saved:
        return False, None, "Could not save the booking. {}".format(save_error)

    return True, booking_id, "Booking request saved."


def cancel_booking(booking_id, path=None):
    """Cancel a Pending booking. Returns (success, message, record).

    Confirmed/Completed/Cancelled bookings cannot be cancelled here because
    this prototype is not connected to real providers.
    """
    if path is None:
        path = BOOKINGS_PATH
    bookings, error = read_json_file(path, list)
    if error:
        return False, error, None

    bookings = [item for item in bookings if isinstance(item, dict)]
    for booking in bookings:
        if booking.get("booking_id") != booking_id:
            continue

        status = booking.get("status", "Pending")
        if status == "Cancelled":
            return False, "This booking is already cancelled.", booking
        if status != "Pending":
            return False, (
                "Only Pending booking requests can be cancelled. This booking "
                "is '{}'.".format(status)), booking

        booking["status"] = "Cancelled"
        history = booking.get("status_history")
        if not isinstance(history, list):
            history = []
        history.append({
            "status": "Cancelled",
            "changed_at": datetime.now().isoformat(timespec="seconds"),
        })
        booking["status_history"] = history

        saved, save_error = write_json_file(path, bookings)
        if not saved:
            return False, "Could not update the booking. {}".format(
                save_error), booking
        return True, "Booking {} was cancelled.".format(booking_id), booking

    return False, "Booking ID not found.", None


# ---------------------------------------------------------------------------
# Customer profile (prototype, stored locally in saved/customers.json)
# ---------------------------------------------------------------------------

EMPTY_PROFILE = {
    "full_name": "",
    "phone": "",
    "email": "",
    "default_area": "",
    "addresses": [],
}


def load_profile(path=None):
    """Load the local prototype profile, returning safe defaults."""
    if path is None:
        path = CUSTOMERS_PATH
    store, _error = read_json_file(path, dict)
    raw = store.get("default") if isinstance(store, dict) else None
    profile = dict(EMPTY_PROFILE)
    profile["addresses"] = []

    if isinstance(raw, dict):
        for field in ("full_name", "phone", "email", "default_area"):
            value = raw.get(field)
            if isinstance(value, str):
                profile[field] = value
        addresses = raw.get("addresses")
        if isinstance(addresses, list):
            profile["addresses"] = [
                str(item) for item in addresses if str(item).strip()]

    return profile


def save_profile(profile, path=None):
    """Save the local prototype profile. Returns (success, message)."""
    if path is None:
        path = CUSTOMERS_PATH
    store, error = read_json_file(path, dict)
    if error:
        backed_up, _backup_path = _backup_corrupted_file(path)
        if not backed_up:
            return False, (
                "The profile file is corrupted and could not be backed up.")
        store = {}

    clean_profile = {
        "full_name": str(profile.get("full_name", "")).strip(),
        "phone": str(profile.get("phone", "")).strip(),
        "email": str(profile.get("email", "")).strip(),
        "default_area": str(profile.get("default_area", "")).strip(),
        "addresses": [
            str(item).strip() for item in profile.get("addresses", [])
            if str(item).strip()
        ],
    }
    store["default"] = clean_profile

    saved, save_error = write_json_file(path, store)
    if not saved:
        return False, "Could not save the profile. {}".format(save_error)
    return True, "Profile saved."


def ensure_data_files():
    """Create empty bookings/profile files so the app never starts blind."""
    if not os.path.exists(BOOKINGS_PATH):
        write_json_file(BOOKINGS_PATH, [])
    if not os.path.exists(CUSTOMERS_PATH):
        write_json_file(CUSTOMERS_PATH, {"default": dict(EMPTY_PROFILE)})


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
