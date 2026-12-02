
import streamlit as st
import json
import tempfile
import sys
import html
import traceback

from pathlib import Path


# ==========================================
# PROJECT IMPORTS
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.ingestion.file_validator import validate_file
from src.extraction.passport_pipeline import process_passport


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="UAE Passport | Data Extraction",
    page_icon="🛂",
    layout="wide"
)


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
        overflow-wrap: anywhere;
    }
</style>
""", unsafe_allow_html=True)


# ==========================================
# HEADER
# ==========================================

st.markdown(
    '<div class="main-title">'
    'UAE Passport Data Extraction & Validation System'
    '</div>',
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


# ==========================================
# DOCUMENT PROCESSING
# ==========================================

if uploaded_file:

    st.info(f"Selected document: {uploaded_file.name}")

    if st.button(
        "Extract Passport Information",
        type="primary",
        use_container_width=True
    ):

        temp_path = None

        try:

            with st.spinner(
                "Extracting and validating passport information..."
            ):

                # Read uploaded document
                file_bytes = uploaded_file.getvalue()

                # Validate document
                validate_file(
                    uploaded_file.name,
                    file_bytes
                )

                # Create temporary document
                with tempfile.NamedTemporaryFile(
                    delete=False,
                    suffix=Path(uploaded_file.name).suffix
                ) as temp_file:

                    temp_file.write(file_bytes)
                    temp_path = Path(temp_file.name)

                # Run complete passport extraction pipeline
                pipeline_result = process_passport(
                    str(temp_path)
                )

                # Prepare results for frontend
                result = {
                    "passport_data": pipeline_result["passport_fields"],
                    "field_validation": pipeline_result["field_validation"],
                    "mrz_data": pipeline_result["mrz_data"],
                    "mrz_validation": pipeline_result["mrz_validation"],
                    "mrz_comparison": pipeline_result["mrz_comparison"]
                }

                st.session_state["passport_result"] = result

            st.success("Passport processing completed successfully!")

        except Exception as error:

            st.error(f"Processing failed: {error}")

            # Display complete traceback in the Streamlit app
            st.exception(error)

            # Print traceback in Streamlit Cloud logs
            traceback.print_exc()

        finally:

            # Delete temporary document
            if temp_path and temp_path.exists():
                temp_path.unlink()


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
            "Detected" if mrz_data.get("mrz_found") else "Not Found"
        )

    with col3:
        st.metric(
            "Field Validation",
            "Passed" if field_validation.get("valid") else "Failed"
        )

    # --------------------------------------
    # PASSPORT DETAILS
    # --------------------------------------

    st.markdown(
        '<div class="section-title">'
        'Extracted Passport Information'
        '</div>',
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

                safe_label = html.escape(display_names[key1])
                safe_value = html.escape(str(value1))

                st.markdown(
                    f"""
                    <div class="passport-card">
                        <div class="field-label">
                            {safe_label}
                        </div>
                        <div class="field-value">
                            {safe_value}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            if i + 1 < len(fields):

                key2, value2 = fields[i + 1]

                with col2:

                    safe_label = html.escape(display_names[key2])
                    safe_value = html.escape(str(value2))

                    st.markdown(
                        f"""
                        <div class="passport-card">
                            <div class="field-label">
                                {safe_label}
                            </div>
                            <div class="field-value">
                                {safe_value}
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

        if field_validation.get("valid"):
            st.success("All field validation checks passed.")
        else:
            st.error("Some field validation checks failed.")

        for error in field_validation.get("errors", []):
            st.write(f"- {error}")

    with col2:

        st.subheader("MRZ Validation")

        if mrz_validation is not None:

            if mrz_validation.get("valid"):
                st.success(
                    "All MRZ check-digit validations passed."
                )
            else:
                st.error("MRZ validation failed.")

            for check, status in mrz_validation.get(
                "checks", {}
            ).items():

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

    if mrz_comparison.get("compared"):

        if mrz_comparison.get("valid"):
            st.success(
                "Extracted passport fields match the MRZ."
            )
        else:
            st.warning(
                "Differences were found between passport fields and MRZ."
            )

        if mrz_comparison.get("mismatches"):
            st.json(mrz_comparison["mismatches"])

    else:

        st.info(
            "Passport and MRZ comparison was not available."
        )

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
        data=json.dumps(result, indent=4, default=str),
        file_name="passport_extracted_data.json",
        mime="application/json",
        use_container_width=True
    )

    st.caption(
        "Note: MRZ check-digit validation checks data consistency "
        "and does not establish passport authenticity."
    )
