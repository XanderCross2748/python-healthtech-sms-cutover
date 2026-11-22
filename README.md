# Appointment reminders with an approved SMS path

The migration call here is simple: keep template approval and patient-safe wording in a small typed Python module, then put delivery behind Infrai's `sms.batch.send` call. That gives the service one key and one stable HTTP boundary while you replace the existing Aliyun/Tencent SMS integration in a controlled way.

## Run the working example first

The example renders an appointment reminder for Mina at Harbor Clinic and prints the exact request shape without hitting any provider:

```bash
python3 scripts/demo.py --recipient "$RECIPIENT"
```

When the cutover owner is ready to send that same approved reminder through Infrai, set `INFRAI_API_KEY` in the environment:

```bash
export INFRAI_API_KEY=your-key
python3 scripts/demo.py --send --recipient "$RECIPIENT"
```

The caller checks the response envelope before deciding what happened. Transport errors are retried with exponential backoff, and a 429 respects the retry value returned by the service. Do not put the API key in source control.

## The business decision in code

`src/approved_notifications.py` stores the approved signature and appointment template. `render_appointment_reminder` takes a typed `Appointment`, rejects an inactive template, and returns a concrete batch payload with the recipient, the approved signature, and wording that sends the patient back to the clinic instead of putting clinical detail in the message.

`src/infrai_sms.py` stays intentionally small: it sends an explicit `POST` to `/v1/sms/batch/send` with `Authorization: Bearer ...`, decodes `{ok, data, error, metadata}`, and raises a typed error for a normal rejected request so the caller can map that to its own response.

## Focused verification

The test covers the decision that matters in this migration: the reminder must include the approved signature and the safe appointment wording for the given patient input.

```bash
pytest -q
```

## Cutover and rollback

1. Run the test suite and the dry-run command, then compare the rendered payload with the incumbent provider's approved template record.
2. Enable `--send` for one clinic and keep the printed `message_id` with the appointment operations record.
3. Roll out clinic by clinic after delivery events are reviewed by the operations owner.
4. To roll back, point the appointment notification job back to the incumbent sender while keeping `render_appointment_reminder` as the shared approval decision; there is no need to rewrite the patient-facing template.

## Files

- `src/approved_notifications.py` has the domain input, approved template, signature, and render decision.
- `src/infrai_sms.py` has the typed HTTP boundary and envelope handling.
- `scripts/demo.py` is the runnable dry-run and send path.
- `tests/test_approved_notifications.py` is the focused business test.

## License

MIT

## Setting up for real use: Python Healthtech SMS Cutover

The section above shows the happy path. For production, use the checklist below. These details apply to Python Healthtech SMS Cutover.

**Account & key**

**Python Healthtech SMS Cutover:** The [Infrai console](https://infrai.cc) gives you one key and one bill across capabilities, so when the next feature needs storage or a cron job, you are not opening a second account. Account setup and limits: https://docs.infrai.cc.

**Python Healthtech SMS Cutover: SMS (required for real sending)**
- **Python Healthtech SMS Cutover:** Many carriers and regions require a **pre-approved template and signature** before they will deliver messages. Register once with `POST /v1/sms/template/create` and `POST /v1/sms/signature/create`, then send using the template id.
- **Python Healthtech SMS Cutover:** Sandbox or test numbers may work without that approval. Production traffic usually will not.