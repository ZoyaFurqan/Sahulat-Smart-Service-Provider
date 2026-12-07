"""
Sahulat - Smart Service Provider (Streamlit interface)

This file contains only the web interface. All data loading, cleaning,
matching, ranking, estimates, booking storage and profile storage live in
app.py so the CLI and the web app share one source of truth.
"""

import html
from datetime import date, datetime, timedelta

import streamlit as st

import app as core


st.set_page_config(
    page_title="Sahulat - Smart Service Provider",
    page_icon="🛠️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Presentation constants
# ---------------------------------------------------------------------------

NAV_ITEMS = [
    "Home",
    "All Services",
    "Find a Provider",
    "Book a Service",
    "My Bookings",
    "Booking History",
    "Saved Estimates",
    "My Profile",
    "Help & Support",
    "About Sahulat",
]

NAV_ICONS = {
    "Home": "🏠",
    "All Services": "🧰",
    "Find a Provider": "🔎",
    "Book a Service": "📝",
    "My Bookings": "📋",
    "Booking History": "🗂️",
    "Saved Estimates": "💰",
    "My Profile": "👤",
    "Help & Support": "❓",
    "About Sahulat": "ℹ️",
}

SERVICE_ICONS = {
    "AC Repair": "❄️",
    "Electrician": "⚡",
    "Plumber": "🔧",
    "Deep Cleaning": "🧹",
    "Carpenter": "🪚",
    "Pest Control": "🐜",
    "GP Consultation": "🩺",
    "Lab Test at Home": "🧪",
    "Physiotherapy Session": "🦵",
    "Dental Check-up": "🦷",
    "Electricity Bill": "💡",
    "Mobile Top-up": "📱",
    "Internet Bill": "🌐",
    "Gas Bill": "🔥",
    "Home Tutor (Math)": "➗",
    "Quran Tutor": "📖",
    "Coding Class": "💻",
}

CATEGORY_ICONS = {
    "Home Services": "🏠",
    "Health": "🩺",
    "Bills & Top-ups": "🧾",
    "Education": "🎓",
}

TIME_SLOTS = [
    "09:00 AM",
    "10:00 AM",
    "11:00 AM",
    "12:00 PM",
    "02:00 PM",
    "03:00 PM",
    "04:00 PM",
    "05:00 PM",
    "07:00 PM",
    "08:00 PM",
]

BOOKING_WIDGET_KEYS = [
    "bk_service",
    "bk_area",
    "bk_provider",
    "bk_name",
    "bk_phone",
    "bk_email",
    "bk_address",
    "bk_area_display",
    "bk_date",
    "bk_time",
    "bk_desc",
    "bk_instr",
]


# ---------------------------------------------------------------------------
# Styling
# ---------------------------------------------------------------------------

def inject_css():
    """Add the Sahulat colour palette and card styles."""
    st.markdown(
        """
        <style>
        :root {
            --sahulat-navy: #0b2545;
            --sahulat-navy-2: #13315c;
            --sahulat-teal: #0f9d8f;
            --sahulat-teal-dark: #0b7d72;
            --sahulat-bg: #f4f8fb;
            --sahulat-ink: #102a43;
            --sahulat-muted: #5b7083;
        }
        .stApp {
            background: linear-gradient(180deg, #f7fbfd 0%, #eef4f8 100%);
        }
        html, body, [class*="css"] {
            font-family: "Segoe UI", "Inter", Arial, sans-serif;
            color: var(--sahulat-ink);
        }
        h1, h2, h3, h4 {
            color: var(--sahulat-navy);
            letter-spacing: -0.01em;
        }
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0b2545 0%, #13315c 100%);
        }
        [data-testid="stSidebar"] * {
            color: #eaf3f9;
        }
        [data-testid="stSidebar"] .stRadio [role="radiogroup"] label {
            padding: 6px 10px;
            border-radius: 9px;
        }
        [data-testid="stSidebar"] .stRadio [role="radiogroup"] label:hover {
            background: rgba(255, 255, 255, 0.10);
        }
        .block-container {
            padding-top: 1.6rem;
            padding-bottom: 3rem;
        }
        .stButton > button {
            background: linear-gradient(90deg, #0f9d8f, #0b7d72);
            color: #ffffff;
            border: 0;
            border-radius: 10px;
            font-weight: 600;
            padding: 0.48rem 1.05rem;
            transition: transform 0.08s ease, box-shadow 0.08s ease;
        }
        .stButton > button:hover {
            transform: translateY(-1px);
            box-shadow: 0 6px 16px rgba(15, 157, 143, 0.28);
            color: #ffffff;
        }
        .hero {
            background:
                radial-gradient(circle at 15% 20%, rgba(20,184,166,0.35), transparent 42%),
                radial-gradient(circle at 85% 15%, rgba(56,189,248,0.22), transparent 40%),
                linear-gradient(120deg, #0b2545 0%, #13315c 55%, #0f5e73 100%);
            border-radius: 20px;
            padding: 38px 34px;
            color: #ffffff;
            margin-bottom: 22px;
            box-shadow: 0 14px 34px rgba(11, 37, 69, 0.20);
        }
        .hero h1 {
            color: #ffffff;
            font-size: 2.55rem;
            margin: 0 0 8px 0;
            line-height: 1.12;
        }
        .hero p {
            color: #d8eaf3;
            font-size: 1.06rem;
            margin: 0 0 18px 0;
            max-width: 720px;
        }
        .hero-tag {
            display: inline-block;
            background: rgba(255, 255, 255, 0.14);
            border: 1px solid rgba(255, 255, 255, 0.28);
            color: #eaf7ff;
            padding: 5px 13px;
            border-radius: 999px;
            font-size: 0.82rem;
            letter-spacing: 0.04em;
            text-transform: uppercase;
            margin-bottom: 14px;
        }
        .section-title {
            font-size: 1.32rem;
            font-weight: 700;
            color: var(--sahulat-navy);
            margin: 26px 0 4px 0;
        }
        .section-sub {
            color: var(--sahulat-muted);
            margin: 0 0 14px 0;
            font-size: 0.96rem;
        }
        .s-card {
            background: #ffffff;
            border: 1px solid #e2ecf3;
            border-radius: 16px;
            padding: 18px 18px 14px 18px;
            box-shadow: 0 6px 18px rgba(11, 37, 69, 0.06);
            height: 100%;
            margin-bottom: 10px;
        }
        .s-card h4 {
            margin: 8px 0 4px 0;
            font-size: 1.08rem;
            color: var(--sahulat-navy);
        }
        .service-emoji {
            font-size: 1.75rem;
            background: #e8f7f4;
            width: 52px;
            height: 52px;
            border-radius: 14px;
            display: flex;
            align-items: center;
            justify-content: center;
        }
        .muted {
            color: var(--sahulat-muted);
            font-size: 0.9rem;
        }
        .small {
            font-size: 0.82rem;
        }
        .price {
            color: var(--sahulat-teal-dark);
            font-weight: 700;
            font-size: 1rem;
            margin: 8px 0 2px 0;
        }
        .badge {
            display: inline-block;
            padding: 4px 11px;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.02em;
        }
        .badge-verified { background: #e6f8f1; color: #0b7d72; }
        .badge-unverified { background: #eef1f4; color: #5b7083; }
        .badge-pending { background: #fff4dc; color: #a56800; }
        .badge-confirmed { background: #e3f0ff; color: #1558a6; }
        .badge-completed { background: #e6f8f1; color: #0b7d72; }
        .badge-cancelled { background: #fdecec; color: #b3261e; }
        .metric-box {
            background: #ffffff;
            border: 1px solid #e2ecf3;
            border-radius: 14px;
            padding: 16px 18px;
            box-shadow: 0 4px 14px rgba(11, 37, 69, 0.05);
        }
        .metric-box .value {
            font-size: 1.6rem;
            font-weight: 800;
            color: var(--sahulat-navy);
        }
        .metric-box .label {
            color: var(--sahulat-muted);
            font-size: 0.86rem;
        }
        .step-card {
            background: #ffffff;
            border: 1px solid #e2ecf3;
            border-radius: 14px;
            padding: 16px 16px 12px 16px;
            height: 100%;
            box-shadow: 0 4px 14px rgba(11, 37, 69, 0.05);
        }
        .step-number {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            width: 32px;
            height: 32px;
            border-radius: 50%;
            background: #e8f7f4;
            color: #0b7d72;
            font-weight: 800;
            margin-bottom: 8px;
        }
        .summary-box {
            background: #ffffff;
            border: 1px solid #dbe9f2;
            border-radius: 16px;
            padding: 20px 22px;
            box-shadow: 0 8px 22px rgba(11, 37, 69, 0.07);
        }
        .summary-row {
            display: flex;
            justify-content: space-between;
            gap: 18px;
            padding: 7px 0;
            border-bottom: 1px dashed #e6eef4;
        }
        .summary-row:last-child { border-bottom: 0; }
        .summary-label { color: var(--sahulat-muted); }
        .summary-value { font-weight: 600; color: var(--sahulat-ink); text-align: right; }
        .success-banner {
            background: linear-gradient(120deg, #0b2545, #0f5e73);
            border-radius: 18px;
            padding: 26px 28px;
            color: #ffffff;
            margin-bottom: 18px;
            box-shadow: 0 12px 28px rgba(11, 37, 69, 0.18);
        }
        .success-banner h2 { color: #ffffff; margin: 0 0 6px 0; }
        .success-banner p { color: #d8eaf3; margin: 0; }
        .sidebar-brand {
            padding: 6px 4px 16px 4px;
            border-bottom: 1px solid rgba(255, 255, 255, 0.16);
            margin-bottom: 12px;
        }
        .sidebar-brand .logo {
            font-size: 1.5rem;
            font-weight: 800;
            letter-spacing: 0.06em;
        }
        .sidebar-brand .tag {
            font-size: 0.78rem;
            color: #a9c7d8;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def esc(value):
    """Escape text that is inserted into HTML."""
    return html.escape(str(value))


def set_flash(kind, message):
    """Remember a message to show after the next rerun."""
    st.session_state["_flash"] = (kind, message)


def show_flash():
    """Display and clear a remembered message."""
    flash = st.session_state.pop("_flash", None)
    if not flash:
        return
    kind, message = flash
    display = getattr(st, kind, st.info)
    display(message)


def init_state():
    defaults = {
        "page": "Home",
        "booking_step": 1,
        "booking_draft": {},
        "last_booking": None,
        "find_query": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def go_to(page):
    """Request a page change, then rerun.

    The sidebar radio is created before page functions run, so we cannot
    change its key directly from a button. Instead we record the requested
    page and apply it before the radio is drawn on the next run.
    """
    st.session_state["_page_request"] = page
    st.rerun()


def clear_booking_widgets():
    for key in BOOKING_WIDGET_KEYS:
        st.session_state.pop(key, None)


def start_booking(service_id=None, area=None, provider_id=None):
    """Open a fresh booking request, optionally pre-filled."""
    draft = {}
    if service_id is not None:
        draft["service_id"] = service_id
    if area is not None:
        draft["area"] = area
    if provider_id is not None:
        draft["provider_id"] = provider_id

    clear_booking_widgets()
    st.session_state["booking_draft"] = draft
    st.session_state["booking_step"] = 1
    st.session_state["last_booking"] = None
    st.session_state["_page_request"] = "Book a Service"
    st.rerun()


def reset_booking():
    """Clear the wizard and start again."""
    clear_booking_widgets()
    st.session_state["booking_draft"] = {}
    st.session_state["booking_step"] = 1


@st.cache_data(show_spinner=False)
def get_project_data():
    services_df, providers_df, error = core.load_data_with_status()
    if error:
        return None, None, error

    missing_services = core.missing_columns(services_df, core.SERVICE_COLUMNS)
    if missing_services:
        return None, None, "services.csv is missing columns: {}".format(
            ", ".join(missing_services))

    missing_providers = core.missing_columns(providers_df, core.PROVIDER_COLUMNS)
    if missing_providers:
        return None, None, "providers.csv is missing columns: {}".format(
            ", ".join(missing_providers))

    services_df, providers_df = core.clean_data(services_df, providers_df)
    return services_df, providers_df, ""


def service_options(services_df):
    """Return ordered labels and a label -> service_id map."""
    ordered = services_df.sort_values(["category", "service_name"])
    labels = []
    label_to_id = {}
    for _, row in ordered.iterrows():
        label = "{} - {} ({})".format(
            row["category"], row["service_name"], row["service_id"])
        labels.append(label)
        label_to_id[label] = row["service_id"]
    return labels, label_to_id


def service_name_map(services_df):
    return {
        row["service_id"]: row["service_name"]
        for _, row in services_df.iterrows()
    }


def category_list(services_df):
    return sorted(services_df["category"].astype(str).unique().tolist())


def provider_count_for_service(providers_df, service_id):
    return int((providers_df["service_id"] == service_id).sum())


def service_icon(service_name, category):
    return SERVICE_ICONS.get(
        service_name, CATEGORY_ICONS.get(category, "🛠️"))


def category_icon(category):
    return CATEGORY_ICONS.get(category, "🗂️")


def status_badge(status):
    css = {
        "Pending": "badge-pending",
        "Confirmed": "badge-confirmed",
        "Completed": "badge-completed",
        "Cancelled": "badge-cancelled",
    }.get(status, "badge-unverified")
    return '<span class="badge {}">{}</span>'.format(
        css, esc(status))


def verified_badge(verified):
    if verified:
        return '<span class="badge badge-verified">Verified</span>'
    return '<span class="badge badge-unverified">Not verified</span>'


def price_range_text(min_price, max_price):
    return "PKR {:,} - {:,}".format(int(min_price), int(max_price))


def render_metric(value, label, column):
    column.markdown(
        '<div class="metric-box"><div class="value">{}</div>'
        '<div class="label">{}</div></div>'.format(esc(value), esc(label)),
        unsafe_allow_html=True,
    )


def page_header(title, subtitle):
    st.markdown(
        '<div class="section-title">{}</div>'
        '<div class="section-sub">{}</div>'.format(esc(title), esc(subtitle)),
        unsafe_allow_html=True,
    )


def render_service_card(row, providers_df, key_prefix, columns=None):
    """Render one service card and a working Book Now button."""
    icon = service_icon(row["service_name"], row["category"])
    count = provider_count_for_service(providers_df, row["service_id"])
    st.markdown(
        """
        <div class="s-card">
            <div class="service-emoji">{icon}</div>
            <h4>{name}</h4>
            <div class="muted">{category} · {sid}</div>
            <div class="price">PKR {min_price:,} – {max_price:,}</div>
            <div class="muted small">{count} providers in dataset</div>
        </div>
        """.format(
            icon=icon,
            name=esc(row["service_name"]),
            category=esc(row["category"]),
            sid=esc(row["service_id"]),
            min_price=int(row["min_price_pkr"]),
            max_price=int(row["max_price_pkr"]),
            count=count,
        ),
        unsafe_allow_html=True,
    )
    if st.button("Book now", key="{}_book_{}".format(
            key_prefix, row["service_id"]), width="stretch"):
        start_booking(service_id=row["service_id"])


def render_provider_card(provider, service_name, key_prefix, area=None,
                         price_text=None, bookable=False):
    """Render one provider card using only real dataset fields."""
    verified = bool(provider["verified"])
    areas = str(provider["areas_served"]).replace(";", ", ")
    st.markdown(
        """
        <div class="s-card">
            <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;">
                <h4 style="margin:0;">{name}</h4>
                {badge}
            </div>
            <div class="muted small">Provider ID: {pid}</div>
            <div class="muted" style="margin-top:8px;"><strong>Service:</strong> {service}</div>
            <div class="muted" style="margin-top:4px;"><strong>Rating:</strong> {rating:.2f} / 5.0</div>
            <div class="muted" style="margin-top:4px;"><strong>Experience:</strong> {experience} years</div>
            <div class="muted" style="margin-top:4px;"><strong>Areas served:</strong> {areas}</div>
            {price}
        </div>
        """.format(
            name=esc(provider["provider_name"]),
            badge=verified_badge(verified),
            pid=esc(provider["provider_id"]),
            service=esc(service_name),
            rating=float(provider["rating_avg"]),
            experience=int(provider["years_experience"]),
            areas=esc(areas),
            price=(
                '<div class="price">{}</div>'.format(esc(price_text))
                if price_text else ""
            ),
        ),
        unsafe_allow_html=True,
    )
    if bookable:
        service_id = str(provider["service_id"])
        if st.button("Book this provider", key="{}_book_{}".format(
                key_prefix, provider["provider_id"]),
                width="stretch"):
            start_booking(
                service_id=service_id,
                area=area,
                provider_id=str(provider["provider_id"]),
            )


def render_step(title, text, number):
    st.markdown(
        """
        <div class="step-card">
            <div class="step-number">{number}</div>
            <h4 style="margin:0 0 4px 0;font-size:1rem;">{title}</h4>
            <div class="muted small">{text}</div>
        </div>
        """.format(number=number, title=esc(title), text=esc(text)),
        unsafe_allow_html=True,
    )


def filter_services(services_df, text):
    if not text:
        return services_df
    needle = text.strip().lower()
    mask = (
        services_df["service_name"].astype(str).str.lower().str.contains(
            needle, regex=False)
        | services_df["category"].astype(str).str.lower().str.contains(
            needle, regex=False)
        | services_df["service_id"].astype(str).str.lower().str.contains(
            needle, regex=False)
    )
    return services_df[mask]


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------

def page_home(services_df, providers_df, area_options):
    verified_count = int(providers_df["verified"].sum())

    st.markdown(
        """
        <div class="hero">
            <div class="hero-tag">Karachi home services</div>
            <h1>Sahulat – Smart Service Provider</h1>
            <p>Your Home Services, Just a Click Away. Browse real services,
            compare provider information from our dataset, and send a booking
            request in a few simple steps.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    metric_cols = st.columns(4)
    render_metric(len(services_df), "Services listed", metric_cols[0])
    render_metric(len(providers_df), "Providers in dataset", metric_cols[1])
    render_metric(verified_count, "Verified providers", metric_cols[2])
    render_metric(len(area_options), "Karachi areas covered", metric_cols[3])

    st.markdown('<div class="section-title">Search services</div>',
                unsafe_allow_html=True)
    st.markdown(
        '<div class="section-sub">Find a service by name, category, or ID.</div>',
        unsafe_allow_html=True)
    search_text = st.text_input(
        "Search services",
        key="home_search",
        label_visibility="collapsed",
        placeholder="Try: AC repair, plumber, tutor, health...",
    )

    if search_text.strip():
        results = filter_services(services_df, search_text)
        if results.empty:
            st.warning("No services match your search. Try another keyword.")
        else:
            st.caption("{} matching service(s)".format(len(results)))
            result_cols = st.columns(3)
            for index, (_, row) in enumerate(results.iterrows()):
                with result_cols[index % 3]:
                    render_service_card(
                        row, providers_df, "home_search_result")

    st.markdown('<div class="section-title">Browse by category</div>',
                unsafe_allow_html=True)
    st.markdown(
        '<div class="section-sub">Every category is loaded from '
        'data/services.csv.</div>', unsafe_allow_html=True)

    categories = category_list(services_df)
    cat_cols = st.columns(max(len(categories), 1))
    for index, category in enumerate(categories):
        cat_services = services_df[
            services_df["category"].astype(str) == category]
        with cat_cols[index % len(cat_cols)]:
            st.markdown(
                """
                <div class="s-card">
                    <div class="service-emoji">{icon}</div>
                    <h4>{category}</h4>
                    <div class="muted small">{count} service(s)</div>
                </div>
                """.format(
                    icon=category_icon(category),
                    category=esc(category),
                    count=len(cat_services),
                ),
                unsafe_allow_html=True,
            )
            if st.button("Explore", key="home_cat_{}".format(category),
                         width="stretch"):
                st.session_state["services_category"] = category
                go_to("All Services")

    st.markdown('<div class="section-title">Popular services</div>',
                unsafe_allow_html=True)
    st.markdown(
        '<div class="section-sub">Ranked by the number of providers in the '
        'dataset.</div>', unsafe_allow_html=True)

    counts = providers_df["service_id"].value_counts()
    popular_ids = counts.head(6).index.tolist()
    popular_rows = services_df[services_df["service_id"].isin(popular_ids)]
    popular_rows = popular_rows.copy()
    popular_rows["_count"] = popular_rows["service_id"].map(
        counts).fillna(0)
    popular_rows = popular_rows.sort_values("_count", ascending=False)

    popular_cols = st.columns(3)
    for index, (_, row) in enumerate(popular_rows.iterrows()):
        with popular_cols[index % 3]:
            render_service_card(row, providers_df, "home_popular")

    st.markdown('<div class="section-title">Featured providers</div>',
                unsafe_allow_html=True)
    st.markdown(
        '<div class="section-sub">Verified providers with the highest '
        'average rating in the dataset.</div>', unsafe_allow_html=True)

    featured = providers_df[providers_df["verified"]].sort_values(
        by=["rating_avg", "years_experience"], ascending=[False, False]
    ).head(4)

    if featured.empty:
        st.info("No verified providers are available in the dataset.")
    else:
        names = service_name_map(services_df)
        featured_cols = st.columns(2)
        for index, (_, provider) in enumerate(featured.iterrows()):
            with featured_cols[index % 2]:
                render_provider_card(
                    provider,
                    names.get(provider["service_id"], provider["service_id"]),
                    "home_featured",
                )

    st.markdown('<div class="section-title">How Sahulat works</div>',
                unsafe_allow_html=True)
    st.markdown(
        '<div class="section-sub">A simple request flow, not an automatic '
        'confirmation.</div>', unsafe_allow_html=True)
    steps = [
        ("Choose a service", "Pick from the real service list."),
        ("Choose area & provider", "See providers who cover your area."),
        ("Add your details", "Share contact, address and timing."),
        ("Send request", "We save it as Pending for confirmation."),
    ]
    step_cols = st.columns(4)
    for index, (title, text) in enumerate(steps):
        with step_cols[index]:
            render_step(title, text, index + 1)

    st.markdown('<div class="section-title">Why choose Sahulat</div>',
                unsafe_allow_html=True)
    st.markdown(
        '<div class="section-sub">Transparent, data-driven, and built for '
        'Karachi.</div>', unsafe_allow_html=True)
    why_cols = st.columns(4)
    why_items = [
        ("Real data only", "Services, prices and providers come from the project CSV files."),
        ("Area matching", "Providers are matched to the area they actually cover."),
        ("Fair ranking", "Verified providers first, then rating, then experience."),
        ("Local prototype", "Your bookings and profile stay in local JSON files."),
    ]
    for index, (title, text) in enumerate(why_items):
        with why_cols[index]:
            render_step(title, text, "✓")

    st.markdown('<div class="section-title">Ready to book?</div>',
                unsafe_allow_html=True)
    quick_cols = st.columns([1, 1, 2])
    if quick_cols[0].button("Quick Book Service", key="home_quick_book",
                            width="stretch"):
        start_booking()
    if quick_cols[1].button("Contact & Help", key="home_help",
                            width="stretch"):
        go_to("Help & Support")
    quick_cols[2].info(
        "This is a prototype request system. A booking starts as Pending and "
        "is not confirmed by a real provider.")


def page_all_services(services_df, providers_df, area_options):
    page_header(
        "All Services",
        "Every service below is loaded from data/services.csv. Prices are "
        "the real estimated ranges from the dataset.",
    )

    search_text = st.text_input(
        "Search by service name",
        key="all_services_search",
        placeholder="Search service name, category, or ID",
    )

    categories = ["All categories"] + category_list(services_df)
    if st.session_state.get("services_category") not in categories:
        st.session_state["services_category"] = "All categories"
    selected_category = st.selectbox(
        "Filter by category", categories, key="services_category")

    filtered = filter_services(services_df, search_text)
    if selected_category != "All categories":
        filtered = filtered[
            filtered["category"].astype(str) == selected_category]

    st.caption("{} service(s) found".format(len(filtered)))

    if filtered.empty:
        st.warning("No services match these filters.")
        return

    ordered = filtered.sort_values(["category", "service_name"])
    card_cols = st.columns(3)
    for index, (_, row) in enumerate(ordered.iterrows()):
        with card_cols[index % 3]:
            render_service_card(row, providers_df, "all_services")

    st.divider()
    st.info(
        "Descriptions are only shown when they exist in the dataset. The "
        "current services.csv does not include a description column, so no "
        "description is invented."
    )


def page_find_provider(services_df, providers_df, area_options):
    page_header(
        "Find a Provider",
        "Choose a service and a Karachi area, then review providers who cover "
        "that area. Results show area coverage from the dataset, not live "
        "availability.",
    )

    if not area_options:
        st.error("No Karachi areas were found in providers.csv.")
        return

    labels, label_to_id = service_options(services_df)

    with st.form("find_provider_form"):
        col1, col2 = st.columns(2)
        with col1:
            selected_label = st.selectbox("Select a service", labels)
        with col2:
            selected_area = st.selectbox("Select your Karachi area", area_options)

        col3, col4 = st.columns(2)
        with col3:
            verified_only = st.checkbox("Only show verified providers")
        with col4:
            sort_choice = st.selectbox(
                "Sort by",
                ["Best match", "Highest rating", "Most experience"],
            )
        submitted = st.form_submit_button("Search Providers", type="primary")

    if submitted:
        st.session_state["find_query"] = {
            "service_id": label_to_id[selected_label],
            "area": selected_area,
            "verified_only": verified_only,
            "sort": sort_choice,
        }

    query = st.session_state.get("find_query")
    if not query:
        st.info("Select a service and area, then click Search Providers.")
        return

    service_row = core.get_service_row(services_df, query["service_id"])
    if service_row is None:
        st.error("The selected service could not be found. Please search again.")
        return

    st.markdown(
        """
        <div class="summary-box" style="margin-bottom:14px;">
            <div class="summary-row"><span class="summary-label">Service</span>
            <span class="summary-value">{service} ({sid})</span></div>
            <div class="summary-row"><span class="summary-label">Area</span>
            <span class="summary-value">{area}</span></div>
            <div class="summary-row"><span class="summary-label">Estimated price</span>
            <span class="summary-value">{price}</span></div>
            <div class="summary-row"><span class="summary-label">Coverage note</span>
            <span class="summary-value">Area coverage only</span></div>
        </div>
        """.format(
            service=esc(service_row["service_name"]),
            sid=esc(service_row["service_id"]),
            area=esc(query["area"]),
            price=price_range_text(
                service_row["min_price_pkr"], service_row["max_price_pkr"]),
        ),
        unsafe_allow_html=True,
    )

    matches = core.find_matching_providers(
        providers_df, query["service_id"], query["area"])
    if query["verified_only"]:
        matches = matches[matches["verified"]]

    if query["sort"] == "Highest rating":
        ranked = matches.sort_values(
            by=["rating_avg", "years_experience", "verified"],
            ascending=[False, False, False],
        ).reset_index(drop=True)
    elif query["sort"] == "Most experience":
        ranked = matches.sort_values(
            by=["years_experience", "rating_avg", "verified"],
            ascending=[False, False, False],
        ).reset_index(drop=True)
    else:
        ranked = core.rank_providers(matches)

    if ranked.empty:
        st.warning(
            "No providers in the dataset cover this area for this service "
            "(with the selected filters). You can still book this service "
            "without choosing a specific provider.")
        if st.button("Book this service without a provider",
                     key="find_book_without"):
            start_booking(
                service_id=query["service_id"], area=query["area"])
        return

    st.caption("{} matching provider(s), best match first.".format(len(ranked)))
    provider_cols = st.columns(2)
    for index, (_, provider) in enumerate(ranked.iterrows()):
        with provider_cols[index % 2]:
            render_provider_card(
                provider,
                service_row["service_name"],
                "find_results",
                area=query["area"],
                price_text="Estimated service price: " + price_range_text(
                    service_row["min_price_pkr"],
                    service_row["max_price_pkr"]),
                bookable=True,
            )

    st.info(
        "A 'Book this provider' button only creates a Pending request. It does "
        "not mean the provider has accepted or is available.")


def page_book_service(services_df, providers_df, area_options):
    page_header(
        "Book a Service",
        "Send a booking request step by step. The request is saved as Pending "
        "and is not confirmed by a real provider in this prototype.",
    )

    if not area_options:
        st.error("No Karachi areas were found in providers.csv.")
        return

    step = int(st.session_state.get("booking_step", 1))
    if step < 1 or step > 6:
        step = 1
        st.session_state["booking_step"] = 1

    draft = st.session_state.setdefault("booking_draft", {})

    if step <= 5:
        st.progress((step - 1) / 5.0)
        st.caption("Step {} of 5".format(step))
        if st.button("Start a new request", key="booking_start_over"):
            reset_booking()
            st.rerun()

    if step == 1:
        booking_step_service(services_df, area_options, draft)
    elif step == 2:
        booking_step_provider(services_df, providers_df, draft)
    elif step == 3:
        booking_step_customer(providers_df, area_options, draft)
    elif step == 4:
        booking_step_appointment(draft)
    elif step == 5:
        booking_step_summary(services_df, providers_df, draft)
    else:
        booking_step_confirmation()


def booking_step_service(services_df, area_options, draft):
    labels, label_to_id = service_options(services_df)
    current_id = draft.get("service_id")
    current_label = None
    for label, service_id in label_to_id.items():
        if service_id == current_id:
            current_label = label
            break
    service_index = labels.index(current_label) if current_label in labels else 0

    current_area = draft.get("area")
    area_index = (
        area_options.index(current_area)
        if current_area in area_options else 0
    )

    with st.form("booking_service_form"):
        st.subheader("Step 1: Service & area")
        selected_label = st.selectbox(
            "Choose a service", labels, index=service_index, key="bk_service")
        selected_area = st.selectbox(
            "Choose your Karachi area", area_options, index=area_index,
            key="bk_area")
        submitted = st.form_submit_button("Continue", type="primary")

    if submitted:
        service_id = label_to_id[selected_label]
        changed = (
            service_id != draft.get("service_id")
            or selected_area != draft.get("area")
        )
        if changed:
            draft.pop("provider_id", None)
            st.session_state.pop("bk_provider", None)
        draft["service_id"] = service_id
        draft["area"] = selected_area
        st.session_state["booking_draft"] = draft
        st.session_state["booking_step"] = 2
        st.rerun()


def booking_step_provider(services_df, providers_df, draft):
    service_id = draft.get("service_id")
    area = draft.get("area")
    service_row = core.get_service_row(services_df, service_id)

    if service_row is None or not area:
        st.error("Your service or area selection is missing. Please start again.")
        if st.button("Restart booking", key="booking_step2_restart"):
            reset_booking()
            st.rerun()
        return

    st.subheader("Step 2: Choose a provider")
    st.caption("{}, {}".format(service_row["service_name"], area))

    matches = core.find_matching_providers(providers_df, service_id, area)
    ranked = core.rank_providers(matches)

    if ranked.empty:
        st.warning(
            "No providers in the dataset cover this area for this service. "
            "You can still continue without a specific provider.")
        provider_labels = ["No specific provider"]
        provider_label_to_id = {"No specific provider": None}
        provider_index = 0
    else:
        st.caption(
            "{} provider(s) cover this area. Best match first.".format(
                len(ranked)))
        provider_cols = st.columns(2)
        for index, (_, provider) in enumerate(ranked.iterrows()):
            with provider_cols[index % 2]:
                render_provider_card(
                    provider, service_row["service_name"],
                    "book_step2_{}".format(index),
                    price_text="Estimated service price: " + price_range_text(
                        service_row["min_price_pkr"],
                        service_row["max_price_pkr"]),
                )

        provider_labels = ["No specific provider"]
        provider_label_to_id = {"No specific provider": None}
        for _, provider in ranked.iterrows():
            label = "{} ({}) - rating {:.2f}".format(
                provider["provider_name"],
                provider["provider_id"],
                float(provider["rating_avg"]),
            )
            provider_labels.append(label)
            provider_label_to_id[label] = str(provider["provider_id"])

        current_provider = draft.get("provider_id")
        provider_index = 0
        for label, provider_id in provider_label_to_id.items():
            if provider_id == current_provider:
                provider_index = provider_labels.index(label)
                break

    selected_label = st.selectbox(
        "Preferred provider", provider_labels, index=provider_index,
        key="bk_provider")

    back_col, next_col = st.columns(2)
    if back_col.button("Back", key="booking_step2_back"):
        st.session_state["booking_step"] = 1
        st.rerun()
    if next_col.button("Continue", key="booking_step2_next", type="primary"):
        draft["provider_id"] = provider_label_to_id[selected_label]
        st.session_state["booking_draft"] = draft
        st.session_state["booking_step"] = 3
        st.rerun()


def booking_step_customer(providers_df, area_options, draft):
    st.subheader("Step 3: Your details")
    profile = core.load_profile()
    customer = draft.get("customer") or {}

    default_name = customer.get("full_name") or profile.get("full_name", "")
    default_phone = customer.get("contact_number") or profile.get("phone", "")
    default_email = customer.get("email") or profile.get("email", "")
    default_address = customer.get("address", "")
    area = draft.get("area", "")

    with st.form("booking_customer_form"):
        full_name = st.text_input("Full name *", value=default_name, key="bk_name")
        col1, col2 = st.columns(2)
        with col1:
            phone = st.text_input(
                "Contact number *", value=default_phone, key="bk_phone",
                placeholder="e.g. 03001234567")
        with col2:
            email = st.text_input(
                "Email (optional)", value=default_email, key="bk_email")
        st.text_input(
            "Selected Karachi area", value=area, disabled=True,
            key="bk_area_display")
        address = st.text_area(
            "Complete home address *", value=default_address, key="bk_address",
            placeholder="House / street / block / landmark")

        st.caption("* Required fields")
        back_col, next_col = st.columns(2)
        back = back_col.form_submit_button("Back")
        submitted = next_col.form_submit_button("Continue", type="primary")

    if back:
        st.session_state["booking_step"] = 2
        st.rerun()

    if submitted:
        errors = []
        if len(full_name.strip()) < 2:
            errors.append("Please enter your full name.")
        if not core.is_valid_pakistani_mobile(phone):
            errors.append(
                "Please enter a valid Pakistani mobile number, for example "
                "03001234567.")
        if not core.is_valid_email(email):
            errors.append("Please enter a valid email address or leave it empty.")
        if len(address.strip()) < 5:
            errors.append("Please enter a complete home address.")
        if not area:
            errors.append("The selected area is missing. Please start again.")

        if errors:
            for error in errors:
                st.error(error)
            return

        draft["customer"] = {
            "full_name": full_name.strip(),
            "contact_number": phone.strip(),
            "email": email.strip(),
            "area": area,
            "address": address.strip(),
        }
        st.session_state["booking_draft"] = draft
        st.session_state["booking_step"] = 4
        st.rerun()


def booking_step_appointment(draft):
    st.subheader("Step 4: Appointment details")
    appointment = draft.get("appointment") or {}

    today = date.today()
    saved_date = core.parse_date(appointment.get("date", ""))
    default_date = saved_date if saved_date and saved_date >= today else (
        today + timedelta(days=1))
    saved_time = appointment.get("time")
    time_index = TIME_SLOTS.index(saved_time) if saved_time in TIME_SLOTS else 0

    with st.form("booking_appointment_form"):
        appointment_date = st.date_input(
            "Appointment date *", value=default_date, min_value=today,
            key="bk_date")
        preferred_time = st.selectbox(
            "Preferred time *", TIME_SLOTS, index=time_index, key="bk_time")
        description = st.text_area(
            "Describe the problem *",
            value=appointment.get("description", ""),
            placeholder="Tell the provider what needs work.",
            key="bk_desc",
        )
        instructions = st.text_area(
            "Additional instructions (optional)",
            value=appointment.get("instructions", ""),
            placeholder="Parking, gate code, preferred contact method...",
            key="bk_instr",
        )

        st.caption("* Required fields")
        back_col, next_col = st.columns(2)
        back = back_col.form_submit_button("Back")
        submitted = next_col.form_submit_button("Continue", type="primary")

    if back:
        st.session_state["booking_step"] = 3
        st.rerun()

    if submitted:
        if appointment_date < today:
            st.error("Appointment date cannot be in the past.")
            return
        if len(description.strip()) < 5:
            st.error("Please describe the problem in a few words.")
            return

        draft["appointment"] = {
            "date": appointment_date.isoformat(),
            "time": preferred_time,
            "description": description.strip(),
            "instructions": instructions.strip(),
        }
        st.session_state["booking_draft"] = draft
        st.session_state["booking_step"] = 5
        st.rerun()


def booking_step_summary(services_df, providers_df, draft):
    st.subheader("Step 5: Review & confirm")
    service_row = core.get_service_row(services_df, draft.get("service_id"))
    provider_row = core.get_provider_row(
        providers_df, draft.get("provider_id"))
    customer = draft.get("customer") or {}
    appointment = draft.get("appointment") or {}

    if service_row is None:
        st.error("The selected service is missing. Please start again.")
        if st.button("Restart booking", key="booking_summary_restart"):
            reset_booking()
            st.rerun()
        return

    provider_text = "No specific provider (request only)"
    if provider_row is not None:
        provider_text = "{} ({})".format(
            provider_row["provider_name"], provider_row["provider_id"])

    rows = [
        ("Customer name", customer.get("full_name", "Not provided")),
        ("Contact number", customer.get("contact_number", "Not provided")),
        ("Email", customer.get("email") or "Not provided"),
        ("Service", "{} ({})".format(
            service_row["service_name"], service_row["service_id"])),
        ("Provider", provider_text),
        ("Area", customer.get("area", draft.get("area", "Not provided"))),
        ("Address", customer.get("address", "Not provided")),
        ("Appointment date", appointment.get("date", "Not provided")),
        ("Preferred time", appointment.get("time", "Not provided")),
        ("Estimated price", price_range_text(
            service_row["min_price_pkr"], service_row["max_price_pkr"])),
        ("Booking status", "Pending"),
    ]

    summary_html = "".join(
        '<div class="summary-row"><span class="summary-label">{}</span>'
        '<span class="summary-value">{}</span></div>'.format(
            esc(label), esc(value))
        for label, value in rows
    )
    st.markdown(
        '<div class="summary-box">{}</div>'.format(summary_html),
        unsafe_allow_html=True,
    )

    description = appointment.get("description", "")
    instructions = appointment.get("instructions", "")
    if description:
        st.write("**Problem description:** {}".format(description))
    if instructions:
        st.write("**Additional instructions:** {}".format(instructions))

    st.info(
        "This creates a Pending booking request. It does not confirm the "
        "provider or a real appointment.")

    back_col, confirm_col = st.columns(2)
    if back_col.button("Back", key="booking_summary_back"):
        st.session_state["booking_step"] = 4
        st.rerun()

    if confirm_col.button("Confirm Booking Request", key="booking_confirm",
                          type="primary"):
        if not core.is_valid_pakistani_mobile(customer.get("contact_number")):
            st.error("The contact number is invalid. Please go back and fix it.")
            return
        if not core.is_today_or_future(appointment.get("date")):
            st.error("The appointment date is invalid or in the past.")
            return

        record = core.build_booking_record(
            service_row, provider_row, customer, appointment)
        success, booking_id, message = core.create_booking(record)

        if not success:
            st.error(message)
            return

        record["booking_id"] = booking_id
        st.session_state["last_booking"] = record
        st.session_state["booking_draft"] = {}
        st.session_state["booking_step"] = 6
        clear_booking_widgets()
        st.rerun()


def booking_step_confirmation():
    booking = st.session_state.get("last_booking")

    if not booking:
        st.info("There is no recent booking to show.")
        if st.button("Start a booking", key="booking_empty_start",
                     type="primary"):
            start_booking()
        return

    service = booking.get("service", {})
    provider = booking.get("provider") or {}
    customer = booking.get("customer", {})
    appointment = booking.get("appointment", {})
    booking_id = booking.get("booking_id", "Unknown")

    st.markdown(
        """
        <div class="success-banner">
            <h2>Booking request received</h2>
            <p>Your request is saved with status <strong>Pending</strong>.
            This prototype does not contact a real provider, so the appointment
            is not confirmed yet.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    rows = [
        ("Booking ID", booking_id),
        ("Status", "Pending"),
        ("Customer", customer.get("full_name", "")),
        ("Service", "{} ({})".format(
            service.get("service_name", ""), service.get("service_id", ""))),
        ("Provider", "{} ({})".format(
            provider.get("provider_name"), provider.get("provider_id"))
            if provider else "No specific provider"),
        ("Area", customer.get("area", "")),
        ("Address", customer.get("address", "")),
        ("Appointment date", appointment.get("date", "")),
        ("Preferred time", appointment.get("time", "")),
        ("Estimated price", price_range_text(
            service.get("min_price_pkr", 0), service.get("max_price_pkr", 0))),
    ]
    summary_html = "".join(
        '<div class="summary-row"><span class="summary-label">{}</span>'
        '<span class="summary-value">{}</span></div>'.format(
            esc(label), esc(value))
        for label, value in rows
    )
    st.markdown(
        '<div class="summary-box">{}</div>'.format(summary_html),
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2)
    if col1.button("View My Bookings", key="booking_confirm_view",
                   type="primary", width="stretch"):
        go_to("My Bookings")
    if col2.button("Book Another Service", key="booking_confirm_again",
                   width="stretch"):
        start_booking()


def page_my_bookings(services_df, providers_df, area_options):
    page_header(
        "My Bookings",
        "Every booking request saved in saved/bookings.json. Booking dates and "
        "appointment dates are shown separately.",
    )

    bookings, error = core.load_bookings_with_status()
    if error:
        st.error(error)
        st.info(
            "The app will keep working. Creating a new booking will move the "
            "corrupted file aside and start a fresh list.")

    if not bookings:
        st.info("No bookings yet. Use 'Book a Service' to create a request.")
        return

    search_col, filter_col = st.columns(2)
    with search_col:
        search_text = st.text_input(
            "Search by booking ID", key="bookings_search",
            placeholder="e.g. BK-20261207...")
    with filter_col:
        status_filter = st.selectbox(
            "Filter by status", ["All"] + list(core.BOOKING_STATUSES),
            key="bookings_status_filter")

    filtered = []
    for booking in bookings:
        booking_id = str(booking.get("booking_id", ""))
        status = str(booking.get("status", "Pending"))
        if search_text and search_text.strip().lower() not in booking_id.lower():
            continue
        if status_filter != "All" and status != status_filter:
            continue
        filtered.append(booking)

    if not filtered:
        st.warning("No bookings match your filters.")
        return

    st.caption("{} booking(s)".format(len(filtered)))

    for booking in reversed(filtered):
        booking_id = str(booking.get("booking_id", "Unknown"))
        service = booking.get("service", {})
        provider = booking.get("provider") or {}
        customer = booking.get("customer", {})
        appointment = booking.get("appointment", {})
        status = str(booking.get("status", "Pending"))

        with st.container(border=True):
            header_col, badge_col = st.columns([3, 1])
            header_col.markdown(
                "**{}**  ·  {}".format(
                    service.get("service_name", "Unknown service"),
                    service.get("service_id", "")),
                unsafe_allow_html=True,
            )
            badge_col.markdown(
                status_badge(status), unsafe_allow_html=True)
            st.caption(
                "Booking ID: {}  ·  Created: {}  ·  Appointment: {} at {}"
                .format(
                    booking_id,
                    booking.get("created_at", "Unknown"),
                    appointment.get("date", "Not set"),
                    appointment.get("time", "Not set"),
                ))

            with st.expander("View booking details"):
                st.write("**Customer:** {}".format(
                    customer.get("full_name", "Not provided")))
                st.write("**Contact:** {}".format(
                    customer.get("contact_number", "Not provided")))
                st.write("**Email:** {}".format(
                    customer.get("email") or "Not provided"))
                st.write("**Area:** {}".format(
                    customer.get("area", "Not provided")))
                st.write("**Address:** {}".format(
                    customer.get("address", "Not provided")))
                st.write("**Provider:** {}".format(
                    "{} ({})".format(
                        provider.get("provider_name"),
                        provider.get("provider_id"))
                    if provider else "No specific provider"))
                st.write("**Estimated price:** {}".format(
                    price_range_text(
                        service.get("min_price_pkr", 0),
                        service.get("max_price_pkr", 0))))
                st.write("**Problem:** {}".format(
                    appointment.get("description", "Not provided")))
                if appointment.get("instructions"):
                    st.write("**Instructions:** {}".format(
                        appointment.get("instructions")))
                st.write("**Status:** {}".format(status))

            if status == "Pending":
                if st.button(
                        "Cancel Pending Request", key="cancel_{}".format(
                            booking_id)):
                    success, message, _record = core.cancel_booking(booking_id)
                    if success:
                        set_flash("success", message)
                        st.rerun()
                    else:
                        st.error(message)
            else:
                st.info(
                    "Only Pending requests can be cancelled locally. "
                    "Confirmation and completion are not connected to real "
                    "providers in this prototype.")


def page_booking_history(services_df, providers_df, area_options):
    page_header(
        "Booking History",
        "A compact view of previous, cancelled and completed bookings. "
        "Confirming and completing bookings requires a real provider system, "
        "which this prototype does not have.",
    )

    bookings = core.load_bookings()
    if not bookings:
        st.info("No booking history yet.")
        return

    history_choice = st.selectbox(
        "Show",
        ["All finished bookings", "All bookings", "Completed", "Confirmed",
         "Cancelled"],
        key="history_filter",
    )

    filtered = []
    for booking in bookings:
        status = str(booking.get("status", "Pending"))
        if history_choice == "All finished bookings":
            if status == "Pending":
                continue
        elif history_choice == "All bookings":
            pass
        elif status != history_choice:
            continue
        filtered.append(booking)

    if not filtered:
        st.info("No bookings match this history filter.")
        return

    rows = []
    for booking in reversed(filtered):
        service = booking.get("service", {})
        provider = booking.get("provider") or {}
        appointment = booking.get("appointment", {})
        rows.append({
            "Booking ID": booking.get("booking_id", "Unknown"),
            "Service": service.get("service_name", "Unknown"),
            "Provider": provider.get("provider_name", "No specific provider"),
            "Appointment date": appointment.get("date", ""),
            "Appointment time": appointment.get("time", ""),
            "Status": booking.get("status", "Pending"),
            "Created": booking.get("created_at", ""),
        })

    st.dataframe(rows, width="stretch", hide_index=True)
    st.caption("{} record(s) shown.".format(len(rows)))


def page_saved_estimates(services_df, providers_df, area_options):
    page_header(
        "Saved Estimates",
        "The original estimate feature is preserved. Records come from "
        "saved/estimates.json and can still be turned into booking requests.",
    )

    estimates = core.load_estimates(core.ESTIMATES_PATH)

    if not estimates:
        st.info("No saved estimates yet. Use Find a Provider to save one.")
        return

    search_text = st.text_input(
        "Search estimates",
        key="estimates_search",
        placeholder="Search by service or area",
    )

    filtered = []
    for estimate in reversed(estimates):
        service = estimate.get("service", {})
        haystack = "{} {} {}".format(
            service.get("service_name", ""),
            service.get("service_id", ""),
            estimate.get("area", ""),
        ).lower()
        if search_text and search_text.strip().lower() not in haystack:
            continue
        filtered.append(estimate)

    if not filtered:
        st.warning("No estimates match your search.")
        return

    st.caption("{} estimate(s)".format(len(filtered)))

    for estimate in filtered:
        service = estimate.get("service", {})
        provider = estimate.get("provider") or {}
        service_id = str(service.get("service_id", ""))
        area = str(estimate.get("area", ""))

        with st.container(border=True):
            st.markdown(
                "**{} ({})**  ·  {}".format(
                    service.get("service_name", "Unknown service"),
                    service_id,
                    area,
                ),
                unsafe_allow_html=True,
            )
            st.caption(
                "Estimate ID: {}  ·  Saved: {}".format(
                    estimate.get("estimate_id", "Unknown"),
                    estimate.get("saved_at", "Unknown"),
                ))
            st.write("**Price range:** {}".format(
                price_range_text(
                    service.get("min_price_pkr", 0),
                    service.get("max_price_pkr", 0))))
            if provider:
                st.write("**Provider:** {} ({}) · Rating {:.2f} · {} years"
                         .format(
                             provider.get("provider_name", "Unknown"),
                             provider.get("provider_id", "?"),
                             float(provider.get("rating_avg", 0)),
                             provider.get("years_experience", 0),
                         ))
            else:
                st.write("**Provider:** None selected")

            if st.button(
                    "Start Booking from this Estimate",
                    key="estimate_book_{}".format(
                        estimate.get("estimate_id", service_id))):
                start_booking(
                    service_id=service_id,
                    area=area,
                    provider_id=provider.get("provider_id"),
                )


def page_my_profile(services_df, providers_df, area_options):
    page_header(
        "My Profile",
        "This profile is stored locally in saved/customers.json. There is no "
        "real authentication or password in this prototype.",
    )

    profile = core.load_profile()

    area_choices = ["No default area"] + area_options
    default_area = profile.get("default_area", "")
    area_index = (
        area_choices.index(default_area)
        if default_area in area_choices else 0
    )

    with st.form("profile_form"):
        st.subheader("Contact details")
        full_name = st.text_input(
            "Full name", value=profile.get("full_name", ""))
        col1, col2 = st.columns(2)
        with col1:
            phone = st.text_input(
                "Phone number", value=profile.get("phone", ""),
                placeholder="e.g. 03001234567")
        with col2:
            email = st.text_input(
                "Email", value=profile.get("email", ""))
        selected_area = st.selectbox(
            "Default Karachi area", area_choices, index=area_index)
        submitted = st.form_submit_button("Save Profile", type="primary")

    if submitted:
        errors = []
        if phone.strip() and not core.is_valid_pakistani_mobile(phone):
            errors.append(
                "Phone number must be a valid Pakistani mobile number or "
                "empty.")
        if not core.is_valid_email(email):
            errors.append("Please enter a valid email address or leave it empty.")

        if errors:
            for error in errors:
                st.error(error)
        else:
            new_profile = dict(profile)
            new_profile.update({
                "full_name": full_name.strip(),
                "phone": phone.strip(),
                "email": email.strip(),
                "default_area": (
                    "" if selected_area == "No default area"
                    else selected_area),
            })
            saved, message = core.save_profile(new_profile)
            if saved:
                set_flash("success", message)
                st.rerun()
            else:
                st.error(message)

    st.divider()
    st.subheader("Saved addresses")
    if profile.get("addresses"):
        for index, address in enumerate(profile["addresses"], start=1):
            st.write("{}. {}".format(index, address))
    else:
        st.info("No saved addresses yet.")

    new_address = st.text_input(
        "Add a saved address", key="new_address",
        placeholder="House / street / block / landmark")
    add_col, remove_col = st.columns(2)
    if add_col.button("Add address", key="add_address"):
        cleaned = new_address.strip()
        if len(cleaned) < 5:
            st.error("Please enter a longer address.")
        else:
            new_profile = dict(profile)
            addresses = list(profile.get("addresses", []))
            if cleaned in addresses:
                st.info("That address is already saved.")
            else:
                addresses.append(cleaned)
                new_profile["addresses"] = addresses
                saved, message = core.save_profile(new_profile)
                if saved:
                    set_flash("success", "Address saved.")
                    st.rerun()
                else:
                    st.error(message)

    if profile.get("addresses"):
        selected_remove = remove_col.selectbox(
            "Address to remove", profile["addresses"], key="remove_address")
        if remove_col.button("Remove selected address", key="remove_address_btn"):
            new_profile = dict(profile)
            addresses = list(profile.get("addresses", []))
            if selected_remove in addresses:
                addresses.remove(selected_remove)
            new_profile["addresses"] = addresses
            saved, message = core.save_profile(new_profile)
            if saved:
                set_flash("success", "Address removed.")
                st.rerun()
            else:
                st.error(message)


def page_help_support(services_df, providers_df, area_options):
    page_header(
        "Help & Support",
        "Answers to common questions about this Sahulat prototype.",
    )

    with st.expander("How do I book a service?"):
        st.write(
            "Open 'Book a Service', choose a service and your Karachi area, "
            "pick a provider (or continue without one), enter your contact "
            "details and appointment preferences, review the summary, then "
            "click 'Confirm Booking Request'.")

    with st.expander("How do I cancel a request?"):
        st.write(
            "Open 'My Bookings', find a booking with status Pending, and click "
            "'Cancel Pending Request'. Confirmed, completed and already "
            "cancelled bookings cannot be cancelled from this prototype.")

    with st.expander("What does 'Verified' mean?"):
        st.write(
            "The verified badge comes from the verified column in "
            "data/providers.csv. It is dataset information only. Sahulat does "
            "not perform live background checks in this prototype.")

    with st.expander("How are estimated prices calculated?"):
        st.write(
            "Prices are the minimum and maximum values from "
            "data/services.csv for the selected service. They are an "
            "estimate range, not a final quote, and they do not change based "
            "on the chosen provider.")

    with st.expander("Does the provider confirm my appointment?"):
        st.write(
            "No. A booking request starts as Pending. This prototype does not "
            "contact real providers, so it does not claim that an appointment "
            "is confirmed. Confirmation and completion require a real "
            "provider system that is not part of this project.")

    with st.expander("Where is my data stored?"):
        st.write(
            "Bookings are stored in saved/bookings.json, estimates in "
            "saved/estimates.json, and your profile in saved/customers.json. "
            "On Streamlit Community Cloud these local files may reset when "
            "the app restarts or is redeployed unless persistent storage is "
            "configured.")

    with st.expander("How are providers matched and ranked?"):
        st.write(
            "Providers are filtered by service and by the Karachi area they "
            "cover. The default ranking puts verified providers first, then "
            "higher rating, then more years of experience, with provider_id as "
            "a final tie-breaker.")

    st.divider()
    st.subheader("Contact information")
    st.info(
        "No real support phone number, email address, or office address is "
        "included in this project's data, so none is invented here. Please use "
        "the in-app Help sections and the pages in the sidebar.")


def page_about(services_df, providers_df, area_options):
    page_header(
        "About Sahulat",
        "Sahulat is a prototype home-service booking request platform for "
        "Karachi.",
    )

    st.markdown(
        """
        <div class="summary-box">
            <h3 style="margin-top:0;">Sahulat – Smart Service Provider</h3>
            <p class="muted">Your Home Services, Just a Click Away.</p>
            <p>Sahulat brings services, providers, areas and estimated prices
            together in one place. It reuses the original provider-finding
            logic and extends it with a complete booking request workflow,
            local booking storage and a customer profile.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="section-title">What is real in this project</div>',
                unsafe_allow_html=True)
    st.write(
        "- {} services and {} providers come from the CSV dataset.".format(
            len(services_df), len(providers_df)))
    st.write(
        "- {} Karachi areas are derived from providers.csv.".format(
            len(area_options)))
    st.write(
        "- Prices are the minimum and maximum ranges in services.csv.")
    st.write(
        "- Provider rating, experience and verification come from "
        "providers.csv.")

    st.markdown('<div class="section-title">Known limitations</div>',
                unsafe_allow_html=True)
    st.write(
        "- This is a prototype. It does not contact real providers or confirm "
        "real appointments.")
    st.write(
        "- Bookings, estimates and profiles are stored in local JSON files, "
        "not a shared database. Cloud storage may not be permanent.")
    st.write(
        "- There is no login or authentication. The profile is a local "
        "prototype record only.")
    st.write(
        "- The app does not show live provider availability.")
    st.write(
        "- Services.csv has no description column, so service descriptions "
        "are not invented.")

    st.markdown('<div class="section-title">Technologies</div>',
                unsafe_allow_html=True)
    st.write(
        "Python, Pandas, Streamlit, CSV datasets, and JSON local storage.")

    st.markdown('<div class="section-title">AI tools declaration</div>',
                unsafe_allow_html=True)
    st.write(
        "AI coding assistance (OpenCode) was used during development. The "
        "application was run and tested against the real CSV files in this "
        "project.")


# ---------------------------------------------------------------------------
# Sidebar and entry point
# ---------------------------------------------------------------------------

def render_sidebar():
    st.sidebar.markdown(
        """
        <div class="sidebar-brand">
            <div class="logo">SAHULAT</div>
            <div class="tag">Smart Service Provider</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    current_page = st.session_state.get("page", "Home")

    # A button may have requested a new page on the previous run. Apply it
    # before the radio widget is created so Streamlit does not complain about
    # modifying an instantiated widget key.
    requested_page = st.session_state.pop("_page_request", None)
    if requested_page in NAV_ITEMS:
        current_page = requested_page
        st.session_state["page"] = requested_page
        st.session_state.pop("nav_radio", None)
    elif current_page not in NAV_ITEMS:
        current_page = "Home"
        st.session_state["page"] = "Home"

    selected = st.sidebar.radio(
        "Navigation",
        NAV_ITEMS,
        index=NAV_ITEMS.index(current_page),
        format_func=lambda item: "{} {}".format(NAV_ICONS[item], item),
        key="nav_radio",
        label_visibility="collapsed",
    )
    st.session_state["page"] = selected

    st.sidebar.markdown("---")
    st.sidebar.caption(
        "Prototype request platform · PKR pricing · Local JSON storage")
    return selected


def main():
    inject_css()
    init_state()
    core.ensure_data_files()

    services_df, providers_df, data_error = get_project_data()
    selected_page = render_sidebar()
    show_flash()

    if data_error:
        st.error(data_error)
        st.info(
            "Please make sure data/services.csv and data/providers.csv exist "
            "and contain the expected columns.")
        st.stop()

    if services_df is None or services_df.empty:
        st.warning("No services are available in data/services.csv.")
        st.stop()

    if providers_df is None:
        providers_df = services_df.iloc[0:0].copy()
        st.warning(
            "Provider data could not be loaded, so provider features are "
            "limited.")

    area_options = core.get_area_list(providers_df)

    pages = {
        "Home": page_home,
        "All Services": page_all_services,
        "Find a Provider": page_find_provider,
        "Book a Service": page_book_service,
        "My Bookings": page_my_bookings,
        "Booking History": page_booking_history,
        "Saved Estimates": page_saved_estimates,
        "My Profile": page_my_profile,
        "Help & Support": page_help_support,
        "About Sahulat": page_about,
    }

    page_function = pages.get(selected_page, page_home)
    page_function(services_df, providers_df, area_options)


main()
