"""Chronological forensic timeline construction."""

from datetime import datetime
from pathlib import Path


def build_timeline(file_path: str | Path, metadata: dict[str, object], acquisition_time: str | None = None) -> list[dict[str, str]]:
    path = Path(file_path)
    events = []
    for key, label in (("creation_timestamp", "File Created"), ("modification_timestamp", "File Modified"), ("access_timestamp", "File Accessed")):
        value = str(metadata.get(key) or "")
        if value:
            events.append({"event_type": label, "event_timestamp": value, "description": f"Timestamp extracted from {path.name}", "source": "Document metadata"})
    if acquisition_time:
        events.append({"event_type": "Evidence Acquired", "event_timestamp": acquisition_time, "description": "Working copy acquired for simulated examination", "source": "Acquisition record"})
    events.sort(key=lambda item: _sort_key(item["event_timestamp"]))
    return events


def _sort_key(value: str) -> datetime:
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).replace(tzinfo=None)
    except ValueError:
        return datetime.max


def find_timestamp_inconsistencies(events: list[dict[str, str]]) -> list[str]:
    warnings = []
    timestamps = [_sort_key(event["event_timestamp"]) for event in events]
    if timestamps != sorted(timestamps):
        warnings.append("Event timestamps are not chronologically ordered.")
    return warnings
