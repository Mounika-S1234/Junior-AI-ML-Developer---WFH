import streamlit as st
from datetime import datetime

from predictor import (
    validate_email,
    validate_date_of_birth,
    parse_float,
    generate_remarks,
)
from repository import create_patient, delete_patient, get_patient, list_patients, update_patient


st.set_page_config(page_title="Health Prediction App", layout="wide")
st.title("Health Prediction Application")

menu = st.sidebar.selectbox("Navigation", ["Create Patient", "View Records"])


def show_patient_form(existing_patient=None):
    if existing_patient:
        st.subheader("Update Patient Record")
    else:
        st.subheader("Add New Patient")

    with st.form(key="patient_form"):
        full_name = st.text_input("Full Name", value=existing_patient["full_name"] if existing_patient else "")
        date_of_birth = st.date_input(
            "Date of Birth",
            value=datetime.strptime(existing_patient["date_of_birth"], "%Y-%m-%d").date()
            if existing_patient
            else datetime.today().date(),
        )
        email = st.text_input("Email Address", value=existing_patient["email"] if existing_patient else "")
        glucose = st.text_input("Glucose", value=str(existing_patient["glucose"]) if existing_patient else "")
        haemoglobin = st.text_input("Haemoglobin", value=str(existing_patient["haemoglobin"]) if existing_patient else "")
        cholesterol = st.text_input("Cholesterol", value=str(existing_patient["cholesterol"]) if existing_patient else "")

        submit_label = "Update Record" if existing_patient else "Create Record"
        submit_button = st.form_submit_button(submit_label)

        if submit_button:
            dob_str = date_of_birth.strftime("%Y-%m-%d")
            errors = []

            if not full_name.strip():
                errors.append("Full name is required.")
            if not validate_email(email):
                errors.append("Enter a valid email address.")
            if not validate_date_of_birth(dob_str):
                errors.append("Date of birth cannot be in the future.")
            valid_glucose, glucose_value = parse_float(glucose)
            if not valid_glucose or glucose_value < 0:
                errors.append("Glucose must be a positive number.")
            valid_haemoglobin, haemoglobin_value = parse_float(haemoglobin)
            if not valid_haemoglobin or haemoglobin_value <= 0:
                errors.append("Haemoglobin must be a positive number.")
            valid_cholesterol, cholesterol_value = parse_float(cholesterol)
            if not valid_cholesterol or cholesterol_value < 0:
                errors.append("Cholesterol must be a positive number.")

            if errors:
                st.error("\n".join(errors))
            else:
                patient_data = {
                    "full_name": full_name.strip(),
                    "date_of_birth": dob_str,
                    "email": email.strip(),
                    "glucose": glucose_value,
                    "haemoglobin": haemoglobin_value,
                    "cholesterol": cholesterol_value,
                    "remarks": generate_remarks(
                        {
                            "glucose": glucose_value,
                            "haemoglobin": haemoglobin_value,
                            "cholesterol": cholesterol_value,
                        }
                    ),
                }

                if existing_patient:
                    update_patient(existing_patient["id"], patient_data)
                    st.success("Patient record updated successfully.")
                    st.session_state.pop("edit_patient_id", None)
                else:
                    create_patient(patient_data)
                    st.success("Patient record created successfully.")


def show_records():
    st.subheader("Patient Records")
    records = list_patients()

    if not records:
        st.info("No patient records found yet. Add a new patient from the Create Patient page.")
        return

    edit_id = st.session_state.get("edit_patient_id")
    selected_id = st.selectbox(
        "Select patient to view or edit",
        [None] + [record["id"] for record in records],
        format_func=lambda x: "Choose a patient" if x is None else f"ID {x}",
    )

    if edit_id:
        patient = get_patient(edit_id)
        if patient:
            st.success("Editing patient record.")
            show_patient_form(existing_patient=patient)
            return
        st.session_state.pop("edit_patient_id", None)

    if selected_id:
        patient = get_patient(selected_id)
        if patient:
            st.write("### Selected Patient")
            st.json({
                "Full Name": patient["full_name"],
                "Date of Birth": patient["date_of_birth"],
                "Email": patient["email"],
                "Glucose": patient["glucose"],
                "Haemoglobin": patient["haemoglobin"],
                "Cholesterol": patient["cholesterol"],
                "Remarks": patient["remarks"],
            })

            if st.button("Edit Selected Record"):
                st.session_state["edit_patient_id"] = selected_id

            if st.button("Delete Selected Record"):
                delete_patient(selected_id)
                st.session_state.pop("edit_patient_id", None)
                st.success("Patient record deleted.")

    st.write("### All Patients")
    st.dataframe(records)


if menu == "Create Patient":
    edit_id = st.session_state.get("edit_patient_id")
    if edit_id:
        selected_patient = get_patient(edit_id)
        if selected_patient:
            show_patient_form(existing_patient=selected_patient)
        else:
            st.warning("The selected patient record is no longer available.")
            st.session_state.pop("edit_patient_id", None)
    else:
        show_patient_form()
else:
    show_records()
