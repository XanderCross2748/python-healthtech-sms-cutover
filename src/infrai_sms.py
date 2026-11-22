"""Small typed boundary for the Infrai SMS batch endpoint."""

from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: object, status: int) -> None:
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail
        self.status = status


@dataclass(frozen=True)
class SmsBatchResult:
    message_id: str


class InfraiSms:
    def __init__(self, api_key: str | None = None, base_url: str = "https://api.infrai.cc") -> None:
        self.api_key = api_key or os.environ.get("INFRAI_API_KEY", "")
        if not self.api_key:
            raise ValueError("INFRAI_API_KEY is required")
        self.base_url = base_url.rstrip("/")

    def batch_send(self, payload: dict[str, Any], attempts: int = 3) -> SmsBatchResult:
        capability_name = "sms.batch.send"
        body = json.dumps(payload).encode("utf-8")
        for attempt in range(attempts):
            request = Request(
                f"{self.base_url}/v1/sms/batch/send",
                data=body,
                method="POST",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
            )
            try:
                with urlopen(request, timeout=20) as response:
                    status = response.status
                    envelope = json.loads(response.read().decode("utf-8"))
            except HTTPError as error:
                status = error.code
                envelope = json.loads(error.read().decode("utf-8"))
            except URLError as error:
                if attempt + 1 == attempts:
                    raise RuntimeError(f"transport error: {error.reason}") from error
                time.sleep(2**attempt)
                continue

            if not envelope.get("ok"):
                detail = envelope.get("error", {})
                if status == 429 and attempt + 1 < attempts:
                    retry_after = detail.get("retry_after", 2**attempt)
                    time.sleep(float(retry_after))
                    continue
                raise InfraiError(str(detail.get("code", "REQUEST_FAILED")), detail, status)
            data = envelope.get("data", {})
            return SmsBatchResult(message_id=str(data.get("message_id", "")))
        raise RuntimeError("batch send attempts exhausted")
