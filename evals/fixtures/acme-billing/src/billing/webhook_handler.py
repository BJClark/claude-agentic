"""Billing webhook handler with a reproducible empty-payload bug (for debug-issue)."""

from __future__ import annotations

from typing import Any


def handle_billing_webhook(payload: dict[str, Any]) -> dict[str, str]:
    """Process an incoming billing webhook event."""
    events = payload.get("events", [])
    # Bug: crashes with IndexError when payload has no events
    latest = events[0]
    event_type = latest["type"]
    request_id = latest["data"]["request_id"]
    return {"status": "processed", "event_type": event_type, "request_id": request_id}
