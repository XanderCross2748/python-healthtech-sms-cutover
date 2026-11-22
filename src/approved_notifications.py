"""Approved appointment notifications and the patient-safety decision."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Appointment:
    patient_phone: str
    patient_name: str
    clinic: str
    starts_at: str


@dataclass(frozen=True)
class ApprovedTemplate:
    name: str
    signature: str
    body: str
    allowed: bool = True


APPOINTMENT_REMINDER = ApprovedTemplate(
    name="appointment-reminder-v1",
    signature="Northstar Health",
    body="{patient_name}, reminder: your appointment at {clinic} is {starts_at}. Reply to the clinic if you need help.",
)


def render_appointment_reminder(appointment: Appointment) -> dict[str, object]:
    """Return the batch request only when the locally approved template is active."""
    if not APPOINTMENT_REMINDER.allowed:
        raise ValueError("notification template is not approved")
    message = APPOINTMENT_REMINDER.body.format(
        patient_name=appointment.patient_name,
        clinic=appointment.clinic,
        starts_at=appointment.starts_at,
    )
    return {
        "messages": [{
            "to": appointment.patient_phone,
            "template_vars": {
                "signature": APPOINTMENT_REMINDER.signature,
                "message": message,
            },
        }],
    }
