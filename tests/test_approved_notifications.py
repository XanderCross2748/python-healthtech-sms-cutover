import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.approved_notifications import Appointment, render_appointment_reminder


def test_appointment_reminder_uses_approved_signature_and_patient_safe_copy() -> None:
    payload = render_appointment_reminder(
        Appointment("+15550101", "Mina", "Harbor Clinic", "2026-11-02 09:30")
    )

    message = payload["messages"][0]
    assert message["to"] == "+15550101"
    variables = message["template_vars"]
    assert variables["signature"] == "Northstar Health"
    assert variables["message"] == (
        "Mina, reminder: your appointment at Harbor Clinic is 2026-11-02 09:30. "
        "Reply to the clinic if you need help."
    )
