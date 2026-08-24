"""Basic, explainable anomaly and limitation detection."""


def detect_anomalies(metadata: dict[str, object], timeline_events: list[dict[str, str]] | None = None) -> list[dict[str, str]]:
    anomalies = []
    username = str(metadata.get("last_saved_by") or metadata.get("author") or "").strip()
    organization = str(metadata.get("organization") or "").strip()
    if not username:
        anomalies.append({"type": "Missing metadata", "description": "No author or last-saved-by value is available.", "significance": "The artifact cannot provide a user label without corroboration.", "severity": "Medium"})
    elif username.lower() in {"user", "admin", "default", "owner"}:
        anomalies.append({"type": "Generic username", "description": f"The username {username!r} is generic or default-like.", "significance": "Generic account labels have weak identifying value.", "severity": "Medium"})
    if username and not organization:
        anomalies.append({"type": "Missing organization", "description": "A user label is present but organization metadata is absent.", "significance": "The lead is less specific and needs independent corroboration.", "severity": "Low"})
    if timeline_events and len(timeline_events) != len(sorted(timeline_events, key=lambda event: event.get("event_timestamp", ""))):
        anomalies.append({"type": "Timestamp inconsistency", "description": "Event values required ordering review.", "significance": "Timeline conclusions should not rely on unverified ordering.", "severity": "Medium"})
    anomalies.append({"type": "Non-unique metadata", "description": "Metadata can be copied, inherited, or edited and does not uniquely identify a person.", "significance": "The hypothesis remains a lead requiring independent corroborating information.", "severity": "High"})
    return anomalies
