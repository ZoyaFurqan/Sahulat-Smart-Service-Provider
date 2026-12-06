import streamlit as st

from app import (
    ESTIMATES_PATH,
    PROVIDER_COLUMNS,
    SERVICE_COLUMNS,
    build_estimate_record,
    clean_data,
    find_matching_providers,
    get_area_list,
    load_data,
    load_estimates,
    rank_providers,
    save_estimate,
    validate_columns,
)


st.set_page_config(page_title="Sahulat - Smart Booking Assistant", page_icon="🛠️", layout="wide")

st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(180deg, #f4fbf8 0%, #eef6ff 100%);
    }
    .sahulat-header {
        background: linear-gradient(90deg, #1f8f5f 0%, #1f6fb2 100%);
        padding: 24px 28px;
        border-radius: 14px;
        color: white;
        margin-bottom: 18px;
    }
    .sahulat-header h1 {
        margin: 0;
        font-size: 2rem;
        color: white;
    }
    .sahulat-header p {
        margin: 6px 0 0 0;
        font-size: 1rem;
        color: #eef9ff;
    }
    .price-box {
        background: #ffffff;
        border-left: 6px solid #1f8f5f;
        padding: 16px 18px;
        border-radius: 10px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
        margin: 10px 0 16px 0;
    }
    .provider-card {
        background: #ffffff;
        border: 1px solid #dbeaf5;
        border-top: 5px solid #1f6fb2;
        padding: 16px;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
        margin-bottom: 12px;
        min-height: 170px;
    }
    .provider-name {
        font-size: 1.1rem;
        font-weight: 700;
        color: #174a6b;
        margin-bottom: 4px;
    }
    .provider-id {
        color: #5f6f7a;
        font-size: 0.9rem;
        margin-bottom: 10px;
    }
    .badge-verified {
        display: inline-block;
        background: #e7f7ef;
        color: #1f8f5f;
        padding: 4px 10px;
        border-radius: 999px;
        font-size: 0.85rem;
        font-weight: 600;
    }
    .badge-unverified {
        display: inline-block;
        background: #f3f4f6;
        color: #5f6f7a;
        padding: 4px 10px;
        border-radius: 999px;
        font-size: 0.85rem;
        font-weight: 600;
    }
    .section-note {
        color: #35566d;
        font-size: 0.95rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="sahulat-header">
        <h1>Sahulat Smart Booking Assistant</h1>
        <p>Find trusted Karachi service providers, see real price ranges, and save an estimate for later.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.info("Note: Provider results show who covers your selected area based on project data. This app does not show live availability.")


@st.cache_data
def get_project_data():
    services_df, providers_df = load_data()
    if services_df is None or providers_df is None:
        return None, None, "Could not load the CSV files. Please make sure data/services.csv and data/providers.csv exist."

    if not validate_columns(services_df, SERVICE_COLUMNS, "data/services.csv"):
        return None, None, "services.csv is missing required columns."

    if not validate_columns(providers_df, PROVIDER_COLUMNS, "data/providers.csv"):
        return None, None, "providers.csv is missing required columns."

    services_df, providers_df = clean_data(services_df, providers_df)
    return services_df, providers_df, ""


services_df, providers_df, data_error = get_project_data()

if data_error:
    st.error(data_error)
    st.stop()

if services_df.empty:
    st.warning("No services are available in the data file.")
    st.stop()

if "search_done" not in st.session_state:
    st.session_state["search_done"] = False
if "selected_service_id" not in st.session_state:
    st.session_state["selected_service_id"] = None
if "selected_area" not in st.session_state:
    st.session_state["selected_area"] = None
if "last_saved_key" not in st.session_state:
    st.session_state["last_saved_key"] = None
if "save_message" not in st.session_state:
    st.session_state["save_message"] = ""


services_sorted = services_df.sort_values(["category", "service_name"]).reset_index(drop=True)
service_options = {}
for _, row in services_sorted.iterrows():
    label = f"{row['category']} - {row['service_name']} ({row['service_id']})"
    service_options[label] = row["service_id"]

area_options = get_area_list(providers_df)

st.subheader("Find a Service Provider")
selection_col1, selection_col2 = st.columns(2)

with selection_col1:
    selected_service_label = st.selectbox("Choose a service", list(service_options.keys()))

with selection_col2:
    if area_options:
        selected_area = st.selectbox("Choose your Karachi area", area_options)
    else:
        selected_area = None
        st.warning("No areas were found in the provider data.")

selected_service_id = service_options[selected_service_label]
selected_service_row = services_df[services_df["service_id"] == selected_service_id].iloc[0]

find_clicked = st.button("Find Providers", type="primary")

if find_clicked:
    st.session_state["search_done"] = True
    st.session_state["selected_service_id"] = selected_service_id
    st.session_state["selected_area"] = selected_area
    st.session_state["save_message"] = ""

if st.session_state["search_done"]:
    current_service_id = st.session_state["selected_service_id"]
    current_area = st.session_state["selected_area"]
    current_service_rows = services_df[services_df["service_id"] == current_service_id]

    if current_service_rows.empty or not current_area:
        st.error("Something went wrong with your selection. Please try again.")
    else:
        current_service = current_service_rows.iloc[0]
        min_price = int(current_service["min_price_pkr"])
        max_price = int(current_service["max_price_pkr"])

        st.markdown(
            f"""
            <div class="price-box">
                <strong>Selected service:</strong> {current_service['service_name']} ({current_service['service_id']})<br>
                <strong>Area:</strong> {current_area}<br>
                <strong>Estimated price range:</strong> PKR {min_price:,} - PKR {max_price:,}
            </div>
            """,
            unsafe_allow_html=True,
        )

        matches = find_matching_providers(providers_df, current_service_id, current_area)
        ranked_matches = rank_providers(matches)

        if ranked_matches.empty:
            st.warning("No providers cover this area for this service. You can still save a price estimate without selecting a provider.")
            if st.button("Save Estimate Without Provider"):
                save_key = f"{current_service['service_id']}|{current_area}|none"
                if st.session_state["last_saved_key"] == save_key:
                    st.session_state["save_message"] = "This estimate was already saved."
                else:
                    record = build_estimate_record(current_service, current_area, None)
                    saved = save_estimate(ESTIMATES_PATH, record)
                    if saved:
                        st.session_state["last_saved_key"] = save_key
                        st.session_state["save_message"] = f"Estimate saved successfully (ID: {record['estimate_id']})."
                    else:
                        st.session_state["save_message"] = "There was a problem saving the estimate."
            if st.session_state["save_message"]:
                if "problem" in st.session_state["save_message"].lower():
                    st.error(st.session_state["save_message"])
                else:
                    st.success(st.session_state["save_message"])
        else:
            st.subheader("Matching Providers")
            st.markdown('<p class="section-note">Best matches are shown first (verified, then rating, then experience).</p>', unsafe_allow_html=True)

            card_columns = st.columns(2)
            for index, (_, provider) in enumerate(ranked_matches.iterrows()):
                verified = bool(provider["verified"])
                badge_class = "badge-verified" if verified else "badge-unverified"
                badge_text = "Verified" if verified else "Not Verified"
                rating_value = float(provider["rating_avg"])
                experience_value = int(provider["years_experience"])

                with card_columns[index % 2]:
                    st.markdown(
                        f"""
                        <div class="provider-card">
                            <div class="provider-name">{provider['provider_name']}</div>
                            <div class="provider-id">Provider ID: {provider['provider_id']}</div>
                            <div><strong>Rating:</strong> {rating_value:.1f} / 5.0</div>
                            <div><strong>Experience:</strong> {experience_value} years</div>
                            <div style="margin-top:10px;"><span class="{badge_class}">{badge_text}</span></div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

            provider_labels = ["Save without selecting a provider"]
            provider_label_to_id = {"Save without selecting a provider": None}
            for _, provider in ranked_matches.iterrows():
                label = f"{provider['provider_name']} ({provider['provider_id']})"
                provider_labels.append(label)
                provider_label_to_id[label] = provider["provider_id"]

            selected_provider_label = st.selectbox("Choose a provider to save (optional)", provider_labels)
            chosen_provider_id = provider_label_to_id[selected_provider_label]

            if st.button("Save Estimate"):
                provider_key = chosen_provider_id if chosen_provider_id is not None else "none"
                save_key = f"{current_service['service_id']}|{current_area}|{provider_key}"

                if st.session_state["last_saved_key"] == save_key:
                    st.session_state["save_message"] = "This estimate was already saved."
                else:
                    chosen_provider_row = None
                    if chosen_provider_id is not None:
                        chosen_rows = ranked_matches[ranked_matches["provider_id"] == chosen_provider_id]
                        if not chosen_rows.empty:
                            chosen_provider_row = chosen_rows.iloc[0]

                    record = build_estimate_record(current_service, current_area, chosen_provider_row)
                    saved = save_estimate(ESTIMATES_PATH, record)
                    if saved:
                        st.session_state["last_saved_key"] = save_key
                        if chosen_provider_row is None:
                            st.session_state["save_message"] = f"Estimate saved successfully without a provider (ID: {record['estimate_id']})."
                        else:
                            st.session_state["save_message"] = f"Estimate saved successfully with {chosen_provider_row['provider_name']} (ID: {record['estimate_id']})."
                    else:
                        st.session_state["save_message"] = "There was a problem saving the estimate. Please check the saved folder and try again."

            if st.session_state["save_message"]:
                if "problem" in st.session_state["save_message"].lower():
                    st.error(st.session_state["save_message"])
                else:
                    st.success(st.session_state["save_message"])

st.divider()
st.subheader("Saved Estimates")
st.caption("These records are loaded from saved/estimates.json using the project's existing save format.")

saved_estimates = load_estimates(ESTIMATES_PATH)

if not saved_estimates:
    st.info("No saved estimates yet.")
else:
    for estimate in reversed(saved_estimates):
        service = estimate.get("service", {})
        provider = estimate.get("provider")
        estimate_id = estimate.get("estimate_id", "Unknown ID")
        saved_at = estimate.get("saved_at", "Unknown time")
        area_name = estimate.get("area", "Unknown area")
        service_name = service.get("service_name", "Unknown service")
        service_id = service.get("service_id", "?")
        min_price = service.get("min_price_pkr", "?")
        max_price = service.get("max_price_pkr", "?")

        with st.expander(f"{service_name} ({service_id}) - {area_name} | {estimate_id}"):
            st.write(f"**Saved at:** {saved_at}")
            st.write(f"**Area:** {area_name}")
            st.write(f"**Price range:** PKR {min_price} - PKR {max_price}")
            if provider:
                verified_text = "Verified" if provider.get("verified") else "Not Verified"
                st.write(f"**Provider:** {provider.get('provider_name', 'Unknown')} ({provider.get('provider_id', '?')})")
                st.write(f"**Rating:** {provider.get('rating_avg', '?')} / 5.0")
                st.write(f"**Experience:** {provider.get('years_experience', '?')} years")
                st.write(f"**Verification:** {verified_text}")
            else:
                st.write("**Provider:** None selected")
