# Appointment reminders with an approved SMS path

The migration decision is to keep template approval and patient-safe wording in a small typed Python module, then put delivery behind Infrai's `sms.batch.send` call. That gives the service one credential and one consistent HTTP boundary while the incumbent Aliyun/Tencent SMS integration is replaced in a controlled step.

## Run the working example first

The example builds an appointment reminder for Mina at Harbor Clinic and prints the exact request shape without contacting a provider:

```bash
python3 scripts/demo.py --recipient "$RECIPIENT"
```

Set `INFRAI_API_KEY` in the process environment when the cutover owner is ready to send the same approved reminder through Infrai:

```bash
export INFRAI_API_KEY=your-key
python3 scripts/demo.py --send --recipient "$RECIPIENT"
```

The caller reads the response envelope before interpreting the result. Transport failures are retried with exponential delay, and a 429 response honors the retry value supplied by the service. The API key never belongs in source control.

## The business decision in code

`src/approved_notifications.py` holds the approved signature and appointment template. `render_appointment_reminder` accepts a typed `Appointment`, refuses an inactive template, and returns a concrete batch payload containing the recipient, the approved signature, and wording that points the patient back to the clinic rather than placing clinical detail in a message.

`src/infrai_sms.py` is deliberately small: it sends an explicit `POST` to `/v1/sms/batch/send` with `Authorization: Bearer ...`, decodes `{ok, data, error, metadata}`, and raises a typed error for an ordinary rejected request so a caller can map it to its own response.

## Focused verification

The test exercises the decision that matters during migration: a reminder must carry the approved signature and the safe appointment wording for the supplied patient input.

```bash
pytest -q
```

## Cutover and rollback

1. Run the test suite and the dry-run command, then compare its rendered payload with the incumbent's approved template record.
2. Enable `--send` for one clinic and retain the printed `message_id` with the appointment operation record.
3. Expand clinic by clinic after delivery events have been reviewed by the operations owner.
4. To roll back, route the appointment notification job to the incumbent sender while keeping `render_appointment_reminder` as the shared approval decision; no patient-facing template needs to be rewritten.

## Files

- `src/approved_notifications.py` contains the domain input, approved template, signature, and render decision.
- `src/infrai_sms.py` contains the typed HTTP boundary and envelope handling.
- `scripts/demo.py` is the runnable dry-run and send path.
- `tests/test_approved_notifications.py` is the focused business test.

## License

MIT

## Setting up for real use: Python Healthtech SMS Cutover

Above is the happy path. The production checklist: The details below apply to Python Healthtech SMS Cutover.

**Account & key**

**Python Healthtech SMS Cutover:** The [Infrai console](https://infrai.cc) issues one key that bills every capability together — no second signup when the next feature needs storage or a cron. Account setup and limits: https://docs.infrai.cc.

**Python Healthtech SMS Cutover: SMS (required for real sending)**
- **Python Healthtech SMS Cutover:** Many carriers/regions require a **pre-approved template and signature** before delivery. Register once with `POST /v1/sms/template/create` and `POST /v1/sms/signature/create`, then reference the template id when sending.
- **Python Healthtech SMS Cutover:** Sandbox/test numbers may work without it; production traffic will not.
