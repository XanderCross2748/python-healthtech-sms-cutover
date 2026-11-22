from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.approved_notifications import Appointment, render_appointment_reminder
from src.infrai_sms import InfraiSms


def main() -> None:
    parser = argparse.ArgumentParser(description="Send one approved appointment reminder")
    parser.add_argument("--send", action="store_true", help="send through Infrai")
    parser.add_argument("--recipient", required=True, help="recipient phone number")
    args = parser.parse_args()
    appointment = Appointment(args.recipient, "Mina", "Harbor Clinic", "2026-11-02 09:30")
    payload = render_appointment_reminder(appointment)
    if not args.send:
        print(json.dumps(payload, indent=2))
        return
    result = InfraiSms().batch_send(payload)
    print(f"sent appointment reminder: {result.message_id}")


if __name__ == "__main__":
    main()
