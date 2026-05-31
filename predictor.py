import re
from datetime import date, datetime
from typing import Dict, Tuple

import requests

HEALTH_API_URL = "https://api.publicapis.org/entries?category=Health"


def validate_email(email: str) -> bool:
    return bool(re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email.strip()))


def validate_date_of_birth(dob: str) -> bool:
    try:
        parsed = datetime.strptime(dob, "%Y-%m-%d").date()
        return parsed <= date.today()
    except ValueError:
        return False


def parse_float(value: str) -> Tuple[bool, float]:
    try:
        return True, float(value)
    except (TypeError, ValueError):
        return False, 0.0


def build_risk_message(glucose: float, haemoglobin: float, cholesterol: float) -> str:
    score = 0
    notes = []

    if glucose >= 126:
        score += 3
        notes.append("high glucose")
    elif glucose >= 100:
        score += 2
        notes.append("elevated glucose")
    else:
        score += 1

    if haemoglobin < 12 or haemoglobin > 17:
        score += 3
        notes.append("abnormal haemoglobin")
    else:
        score += 1

    if cholesterol >= 240:
        score += 3
        notes.append("high cholesterol")
    elif cholesterol >= 200:
        score += 2
        notes.append("borderline cholesterol")
    else:
        score += 1

    if score >= 8:
        return "High risk of metabolic or cardiovascular conditions based on the entered biomarkers."
    if score >= 6:
        return "Moderate risk detected; monitor diet, exercise, and consult a healthcare provider."
    return "Low risk based on the current blood test data, but keep regular checkups."


def fetch_external_health_context() -> str:
    try:
        response = requests.get(HEALTH_API_URL, timeout=5)
        response.raise_for_status()
        data = response.json()
        total = data.get("count") or len(data.get("entries", []))
        return f" External health API verified {total} publicly listed health services."
    except Exception:
        return " External health API could not be reached; local predictive analysis is used."


def generate_remarks(patient_data: Dict[str, str]) -> str:
    glucose = float(patient_data["glucose"])
    haemoglobin = float(patient_data["haemoglobin"])
    cholesterol = float(patient_data["cholesterol"])
    risk_message = build_risk_message(glucose, haemoglobin, cholesterol)
    api_context = fetch_external_health_context()
    return f"{risk_message}{api_context}"
