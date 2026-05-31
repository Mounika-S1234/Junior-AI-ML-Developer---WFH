from datetime import datetime
from typing import List, Optional, Dict, Any

from database import get_connection


def create_patient(patient_data: Dict[str, Any]) -> int:
    conn = get_connection()
    with conn:
        cursor = conn.execute(
            """
            INSERT INTO patients (
                full_name,
                date_of_birth,
                email,
                glucose,
                haemoglobin,
                cholesterol,
                remarks,
                created_at,
                updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                patient_data["full_name"],
                patient_data["date_of_birth"],
                patient_data["email"],
                patient_data["glucose"],
                patient_data["haemoglobin"],
                patient_data["cholesterol"],
                patient_data["remarks"],
                datetime.utcnow().isoformat(),
                datetime.utcnow().isoformat(),
            ),
        )
    conn.close()
    return cursor.lastrowid


def list_patients() -> List[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.execute("SELECT * FROM patients ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_patient(patient_id: int) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.execute("SELECT * FROM patients WHERE id = ?", (patient_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def update_patient(patient_id: int, patient_data: Dict[str, Any]) -> bool:
    conn = get_connection()
    with conn:
        cursor = conn.execute(
            """
            UPDATE patients
            SET full_name = ?,
                date_of_birth = ?,
                email = ?,
                glucose = ?,
                haemoglobin = ?,
                cholesterol = ?,
                remarks = ?,
                updated_at = ?
            WHERE id = ?
            """,
            (
                patient_data["full_name"],
                patient_data["date_of_birth"],
                patient_data["email"],
                patient_data["glucose"],
                patient_data["haemoglobin"],
                patient_data["cholesterol"],
                patient_data["remarks"],
                datetime.utcnow().isoformat(),
                patient_id,
            ),
        )
    conn.close()
    return cursor.rowcount > 0


def delete_patient(patient_id: int) -> bool:
    conn = get_connection()
    with conn:
        cursor = conn.execute("DELETE FROM patients WHERE id = ?", (patient_id,))
    conn.close()
    return cursor.rowcount > 0
