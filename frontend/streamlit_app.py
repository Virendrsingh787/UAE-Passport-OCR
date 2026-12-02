
import streamlit as st
import requests
import json

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="UAE Passport | Data Extraction",
    page_icon="🛂",
    layout="wide"
)

API_URL = "http://127.0.0.1:8000/upload"


# ==========================================
# CUSTOM STYLING
# ==========================================

st.markdown("""
<style>
    .main-title {
        font-size: 32px;
        font-weight: 700;
        color: #17365D;
        margin-bottom: 5px;
    }

    .sub-title {
        font-size: 15px;
        color: #64748b;
        margin-bottom: 25px;
    }

    .section-title {
        font-size: 21px;
        font-weight: 600;
        color: #17365D;
        margin-top: 15px;
        margin-bottom: 15px;
    }

    .passport-card {
        background-color: #f8fafc;
        padding: 15px;
        border-radius: 8px;
        border: 1px solid #e2e8f0;
        margin-bottom: 12px;
    }

    .field-label {
        color: #64748b;
        font-size: 13px;
    }

    .field-value {
        color: #1e293b;
        font-size: 16px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)


# ==========================================
# HEADER
# ==========================================

st.markdown(
    '<div class="main-title">UAE Passport Data Extraction & Validation System</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">'
    'Automated passport document processing, information extraction '
    'and MRZ validation.'
    '</div>',
    unsafe_allow_html=True
)

st.divider()


# ==========================================
# DOCUMENT UPLOAD
# ==========================================

st.markdown(
    '<div class="section-title">Document Upload</div>',
    unsafe_allow_html=True
)

uploaded_file = st.file_uploader(
    "Select a passport document",
    type=["pdf", "png", "jpg", "jpeg", "docx"],
    help="Supported formats: PDF, PNG, JPG, JPEG and DOCX"
)

if uploaded_file:

    st.info(f"Selected document: {uploaded_file.name}")

    if st.button(
        "Extract Passport Information",
        type="primary",
        use_container_width=True
    ):

        with st.spinner("Extracting and validating passport information..."):

            try:
                response = requests.post(
                    API_URL,
                    files={
                        "file": (
                            uploaded_file.name,
                            uploaded_file.getvalue(),
                            uploaded_file.type
                        )
                    },
                    timeout=180
                )

                if response.status_code == 200:

                    result = response.json()

                    st.session_state["passport_result"] = result

                else:
                    st.error(
                        f"Processing failed: {response.text}"
                    )

            except requests.exceptions.RequestException as error:
                st.error(f"API connection error: {error}")


# ==========================================
# DISPLAY RESULTS
# ==========================================

if "passport_result" in st.session_state:

    result = st.session_state["passport_result"]

    passport_data = result["passport_data"]
    field_validation = result["field_validation"]
    mrz_data = result["mrz_data"]
    mrz_validation = result["mrz_validation"]
    mrz_comparison = result["mrz_comparison"]

    st.divider()

    # --------------------------------------
    # PROCESSING STATUS
    # --------------------------------------

    st.markdown(
        '<div class="section-title">Processing Summary</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Document Processing", "Completed")

    with col2:
        st.metric(
            "MRZ Detection",
            "Detected" if mrz_data["mrz_found"] else "Not Found"
        )

    with col3:
        st.metric(
            "Field Validation",
            "Passed" if field_validation["valid"] else "Failed"
        )

    # --------------------------------------
    # PASSPORT DETAILS
    # --------------------------------------

    st.markdown(
        '<div class="section-title">Extracted Passport Information</div>',
        unsafe_allow_html=True
    )

    display_names = {
        "name": "Full Name",
        "passport_number": "Passport Number",
        "nationality": "Nationality",
        "date_of_birth": "Date of Birth",
        "gender": "Gender",
        "place_of_birth": "Place of Birth",
        "date_of_issue": "Date of Issue",
        "date_of_expiry": "Date of Expiry"
    }

    # Hide empty and unnecessary fields
    visible_fields = {
        key: value
        for key, value in passport_data.items()
        if key in display_names and value not in (None, "")
    }

    if visible_fields:

        fields = list(visible_fields.items())

        for i in range(0, len(fields), 2):

            col1, col2 = st.columns(2)

            key1, value1 = fields[i]

            with col1:
                st.markdown(
                    f"""
                    <div class="passport-card">
                        <div class="field-label">
                            {display_names[key1]}
                        </div>
                        <div class="field-value">
                            {value1}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            if i + 1 < len(fields):

                key2, value2 = fields[i + 1]

                with col2:
                    st.markdown(
                        f"""
                        <div class="passport-card">
                            <div class="field-label">
                                {display_names[key2]}
                            </div>
                            <div class="field-value">
                                {value2}
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

    else:
        st.warning("No passport information was extracted.")

    # --------------------------------------
    # VALIDATION RESULTS
    # --------------------------------------

    st.divider()

    st.markdown(
        '<div class="section-title">Validation Results</div>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Field Validation")

        if field_validation["valid"]:
            st.success("All field validation checks passed.")
        else:
            st.error("Some field validation checks failed.")

        if field_validation.get("errors"):
            for error in field_validation["errors"]:
                st.write(f"- {error}")

    with col2:
        st.subheader("MRZ Validation")

        if mrz_validation is not None:

            if mrz_validation["valid"]:
                st.success("All MRZ check-digit validations passed.")
            else:
                st.error("MRZ validation failed.")

            for check, status in mrz_validation["checks"].items():

                st.write(
                    f"{'✅' if status else '❌'} "
                    f"{check.replace('_', ' ').title()}"
                )

        else:
            st.info("MRZ validation was not available.")

    # --------------------------------------
    # PASSPORT AND MRZ COMPARISON
    # --------------------------------------

    st.subheader("Passport and MRZ Comparison")

    if mrz_comparison["compared"]:

        if mrz_comparison["valid"]:
            st.success("Extracted passport fields match the MRZ.")
        else:
            st.warning("Differences were found between passport fields and MRZ.")

        if mrz_comparison["mismatches"]:
            st.json(mrz_comparison["mismatches"])

    else:
        st.info("Passport and MRZ comparison was not available.")

    # --------------------------------------
    # TECHNICAL DETAILS
    # --------------------------------------

    with st.expander("View Technical Details"):

        st.subheader("MRZ Data")
        st.json(mrz_data)

        st.subheader("MRZ Comparison")
        st.json(mrz_comparison)

    # --------------------------------------
    # DOWNLOAD RESULTS
    # --------------------------------------

    st.divider()

    st.download_button(
        label="Download Extracted Passport Data (JSON)",
        data=json.dumps(result, indent=4),
        file_name="passport_extracted_data.json",
        mime="application/json",
        use_container_width=True
    )

    st.caption(
        "Note: MRZ check-digit validation checks data consistency "
        "and does not establish passport authenticity."
    )
