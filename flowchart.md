# Sahulat – Smart Service Provider Flowcharts

This document describes the upgraded application flow. The web app has 10 pages and a complete booking request workflow. All business logic is shared from `app.py`, and all user data is stored locally in JSON files.

---

## 1) Overall Application Flow

```mermaid
flowchart TD
    Start([User opens Sahulat]) --> LoadCSS[Apply Sahulat theme and sidebar]
    LoadCSS --> Init[Initialize session state]
    Init --> EnsureFiles[Create bookings.json and customers.json if missing]
    EnsureFiles --> LoadData[Load services.csv and providers.csv]
    LoadData --> DataOK{Files exist and expected columns are present?}
    DataOK -- No --> DataError[Show friendly error and stop page safely]
    DataOK -- Yes --> CleanData[Validate and clean data types]
    CleanData --> Areas[Build Karachi area list]
    Areas --> Nav{Sidebar page selected}

    Nav -- Home --> Home[Search, categories, popular services, featured providers]
    Nav -- All Services --> AllServices[Search and filter service cards]
    Nav -- Find a Provider --> FindProvider[Match, filter and rank providers]
    Nav -- Book a Service --> Booking[Booking request wizard]
    Nav -- My Bookings --> MyBookings[Search, filter and cancel Pending requests]
    Nav -- Booking History --> History[View finished and cancelled bookings]
    Nav -- Saved Estimates --> Estimates[View preserved estimates.json records]
    Nav -- My Profile --> Profile[Save local profile and addresses]
    Nav -- Help and Support --> Help[FAQ and honest support notes]
    Nav -- About Sahulat --> About[Scope, limitations and AI declaration]

    Home --> Action{User action}
    AllServices --> Action
    FindProvider --> Action
    MyBookings --> Action
    History --> Action
    Estimates --> Action
    Profile --> Action
    Help --> Action
    About --> Action

    Action -- Book now / Book this provider / Start from estimate --> Booking
    Action -- Cancel a Pending booking --> CancelFlow[Update status to Cancelled]
    Action -- Save profile or address --> ProfileSave[Write customers.json safely]
    Action -- Save estimate --> EstimateSave[Write estimates.json safely]
    CancelFlow --> MyBookings
    ProfileSave --> Profile
    EstimateSave --> Estimates
```

---

## 2) Complete Booking Request Workflow

```mermaid
flowchart TD
    BStart([Open Book a Service]) --> BState[Read booking step and draft from session state]
    BState --> Step1

    Step1[Step 1: Choose service and Karachi area] --> Step1Valid{Selections valid?}
    Step1Valid -- No --> Step1Error[Show error and stay on step]
    Step1Error --> Step1
    Step1Valid -- Yes --> Step1Store[Store service and area]
    Step1Store --> Step2

    Step2[Step 2: Find matching providers] --> Match[Filter by service_id and area]
    Match --> Rank[Rank: verified, rating, experience, provider_id]
    Rank --> HasProviders{Any providers?}
    HasProviders -- No --> NoProvider[Show no-match warning]
    NoProvider --> ProviderChoice
    HasProviders -- Yes --> ShowProviders[Show real provider cards]
    ShowProviders --> ProviderChoice[Customer chooses provider or No specific provider]
    ProviderChoice --> Step3

    Step3[Step 3: Customer details] --> ValidateCustomer{Name, phone, email, area and address valid?}
    ValidateCustomer -- No --> CustomerErrors[Show field errors and stay on step]
    CustomerErrors --> Step3
    ValidateCustomer -- Yes --> StoreCustomer[Store customer details]
    StoreCustomer --> Step4

    Step4[Step 4: Appointment details] --> ValidateAppt{Date today/future and description provided?}
    ValidateAppt -- No --> ApptErrors[Show date/description errors and stay on step]
    ApptErrors --> Step4
    ValidateAppt -- Yes --> StoreAppt[Store date, time, description and instructions]
    StoreAppt --> Step5

    Step5[Step 5: Review summary] --> Summary[Show customer, service, provider, area, address, date, time, price and Pending status]
    Summary --> Confirm{Confirm Booking Request?}
    Confirm -- Back --> Step4
    Confirm -- No --> Summary

    Confirm -- Yes --> Revalidate{Phone and appointment date still valid?}
    Revalidate -- No --> SummaryError[Show error and stay on summary]
    SummaryError --> Summary
    Revalidate -- Yes --> Duplicate{Same active booking already exists?}
    Duplicate -- Yes --> DuplicateError[Show existing booking ID and do not save]
    DuplicateError --> Summary
    Duplicate -- No --> GenerateID[Generate unique booking ID]
    GenerateID --> SaveBooking[Append booking to saved/bookings.json atomically]
    SaveBooking --> SaveOK{Save successful?}
    SaveOK -- No --> SaveError[Show save error and stay on summary]
    SaveError --> Summary
    SaveOK -- Yes --> Step6

    Step6[Step 6: Confirmation screen] --> ShowConfirmation[Show booking ID, summary and Pending status]
    ShowConfirmation --> AwaitNote[Explain the request awaits provider confirmation]
    AwaitNote --> AfterAction{Next action}
    AfterAction -- View My Bookings --> MyBookingsPage[Open My Bookings]
    AfterAction -- Book Another Service --> NewBooking[Reset wizard and open Book a Service]
```

---

## 3) Booking Persistence and Cancellation

```mermaid
flowchart TD
    CStart([Booking action]) --> ReadFile[Read saved/bookings.json with safe JSON reader]
    ReadFile --> FileOK{Valid JSON list?}
    FileOK -- Missing or empty --> EmptyList[Use empty booking list]
    FileOK -- Corrupt --> Backup[Move corrupt file aside as .corrupt-TIMESTAMP]
    Backup --> EmptyList
    FileOK -- Yes --> Bookings[Use existing booking records]

    EmptyList --> CreateAction
    Bookings --> CreateAction{Create or cancel?}

    CreateAction -- Create --> Fingerprint[Build duplicate fingerprint]
    Fingerprint --> CheckDup{Same active request exists?}
    CheckDup -- Yes --> RejectDup[Return existing booking ID and message]
    CheckDup -- No --> NewID[Generate unique BK- ID]
    NewID --> Append[Append Pending record with status history]
    Append --> AtomicWrite[Write temp file then atomic replace]
    AtomicWrite --> CreateResult{Write successful?}
    CreateResult -- Yes --> Created[Show confirmation screen]
    CreateResult -- No --> CreateError[Show save error]

    CreateAction -- Cancel --> FindID[Find booking by ID]
    FindID --> Found{Booking found?}
    Found -- No --> NotFound[Show Booking ID not found]
    Found -- Yes --> IsPending{Status is Pending?}
    IsPending -- No --> NotAllowed[Only Pending requests can be cancelled]
    IsPending -- Yes --> SetCancelled[Set status Cancelled and add history entry]
    SetCancelled --> AtomicWrite
```

---

## 4) JSON Error Handling

```mermaid
flowchart TD
    JStart([Read a JSON file]) --> Exists{File exists?}
    Exists -- No --> DefaultEmpty[Return empty list or dictionary]
    Exists -- Yes --> Readable{Can be opened?}
    Readable -- No --> ReadError[Return readable error message]
    Readable -- Yes --> Empty{File is empty?}
    Empty -- Yes --> DefaultEmpty
    Empty -- No --> Parse{Valid JSON?}
    Parse -- No --> InvalidError[Return invalid JSON error]
    Parse -- Wrong shape --> ShapeError[Return wrong format error]
    Parse -- Yes --> ReturnData[Return parsed data]

    DefaultEmpty --> Caller[Caller shows info/error without crashing]
    ReadError --> Caller
    InvalidError --> Caller
    ShapeError --> Caller
    ReturnData --> Caller
```

---

## Notes

- The Streamlit UI never duplicates CSV matching, ranking, estimate, booking, or profile logic; it calls the shared functions in `app.py`.
- The sidebar uses a page request token so buttons can navigate safely without modifying an already-created widget key.
- The booking ID includes a timestamp and random digits, and is checked against existing IDs.
- Only Pending bookings can be cancelled locally. Confirmation and completion are intentionally not available because they would require a real provider system.
- Missing or corrupted JSON never crashes the app. Corrupted booking/profile files are backed up before a fresh file is used.
