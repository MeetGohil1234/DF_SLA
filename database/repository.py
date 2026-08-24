"""Parameterized database operations used by the Tkinter application."""

from datetime import datetime, timezone
from typing import Any

from database.database import get_connection


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def create_case(case_number: str, title: str, description: str, hypothesis: str) -> int:
    timestamp = utc_now()
    with get_connection() as connection:
        cursor = connection.execute(
            "INSERT INTO cases (case_number, title, description, hypothesis, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
            (case_number, title, description, hypothesis, timestamp, timestamp),
        )
        return int(cursor.lastrowid)


def add_evidence(case_id: int, evidence_number: str, evidence_type: str, filename: str, description: str, examiner: str, is_simulated: bool = True) -> int:
    with get_connection() as connection:
        cursor = connection.execute(
            "INSERT INTO evidence (case_id, evidence_number, evidence_type, filename, description, acquisition_datetime, examiner, is_simulated) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (case_id, evidence_number, evidence_type, filename, description, utc_now(), examiner, int(is_simulated)),
        )
        return int(cursor.lastrowid)


def insert_hashes(evidence_id: int, hashes: dict[str, str]) -> None:
    with get_connection() as connection:
        for algorithm, value in hashes.items():
            connection.execute(
                "INSERT OR IGNORE INTO hash_records (evidence_id, algorithm, hash_value, calculated_at, verification_status) VALUES (?, ?, ?, ?, ?)",
                (evidence_id, algorithm, value, utc_now(), "Calculated"),
            )


def insert_metadata(evidence_id: int, values: dict[str, Any]) -> None:
    fields = ("file_name", "file_type", "author", "last_saved_by", "organization", "creation_timestamp", "modification_timestamp", "access_timestamp", "software", "software_version", "file_size", "extraction_tool")
    payload = [values.get(field, "") for field in fields]
    with get_connection() as connection:
        connection.execute(
            f"INSERT INTO metadata (evidence_id, {', '.join(fields)}, extracted_at) VALUES (?, {', '.join('?' for _ in fields)}, ?)",
            (evidence_id, *payload, utc_now()),
        )


def insert_timeline(evidence_id: int, events: list[dict[str, str]]) -> None:
    with get_connection() as connection:
        connection.executemany(
            "INSERT INTO timeline_events (evidence_id, event_type, event_timestamp, description, source) VALUES (?, ?, ?, ?, ?)",
            [(evidence_id, event["event_type"], event["event_timestamp"], event["description"], event["source"]) for event in events],
        )


def insert_correlations(case_id: int, evidence_id: int, values: list[dict[str, str]]) -> None:
    with get_connection() as connection:
        connection.executemany(
            "INSERT INTO correlations (case_id, evidence_id, finding, relationship_explanation, confidence, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            [(case_id, evidence_id, item["finding"], item["explanation"], item["confidence"], utc_now()) for item in values],
        )


def insert_anomalies(case_id: int, evidence_id: int, values: list[dict[str, str]]) -> None:
    with get_connection() as connection:
        connection.executemany(
            "INSERT INTO anomalies (case_id, evidence_id, anomaly_type, description, significance, severity, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            [(case_id, evidence_id, item["type"], item["description"], item["significance"], item["severity"], utc_now()) for item in values],
        )


def record_log(case_id: int, examiner: str, action: str, tool: str, result: str, notes: str = "", evidence_id: int | None = None) -> None:
    with get_connection() as connection:
        connection.execute(
            "INSERT INTO investigation_log (case_id, logged_at, examiner, action, evidence_id, tool, result, notes) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (case_id, utc_now(), examiner, action, evidence_id, tool, result, notes),
        )


def record_custody(evidence_id: int, handler: str, action: str, reason: str, transfer_from: str = "", transfer_to: str = "", integrity_hash: str = "") -> None:
    with get_connection() as connection:
        connection.execute(
            "INSERT INTO chain_of_custody (evidence_id, handled_by, handled_at, action, reason, transfer_from, transfer_to, integrity_hash) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (evidence_id, handler, utc_now(), action, reason, transfer_from, transfer_to, integrity_hash),
        )


def fetch_all(table: str) -> list[dict[str, Any]]:
    allowed = {"cases", "evidence", "hash_records", "metadata", "timeline_events", "correlations", "anomalies", "investigation_log", "chain_of_custody", "reports"}
    if table not in allowed:
        raise ValueError("Unsupported table")
    with get_connection() as connection:
        return [dict(row) for row in connection.execute(f"SELECT * FROM {table} ORDER BY 1 DESC")]


def dashboard_stats(case_id: int | None = None) -> dict[str, int]:
    filters = " WHERE case_id = ?" if case_id else ""
    parameter = (case_id,) if case_id else ()
    with get_connection() as connection:
        evidence = connection.execute(f"SELECT COUNT(*) FROM evidence{filters}", parameter).fetchone()[0]
        files = evidence
        deleted_query = f"SELECT COUNT(*) FROM evidence{filters} AND (status LIKE '%Deleted%' OR status LIKE '%Recovered%')" if filters else "SELECT COUNT(*) FROM evidence WHERE status LIKE '%Deleted%' OR status LIKE '%Recovered%'"
        deleted = connection.execute(deleted_query, parameter).fetchone()[0]
        recovered = connection.execute(f"SELECT COUNT(*) FROM evidence{filters} AND status LIKE '%Recovered%'" if filters else "SELECT COUNT(*) FROM evidence WHERE status LIKE '%Recovered%'", parameter).fetchone()[0]
        query = "SELECT COUNT(*) FROM metadata WHERE evidence_id IN (SELECT evidence_id FROM evidence WHERE case_id = ?)" if case_id else "SELECT COUNT(*) FROM metadata"
        metadata = connection.execute(query, parameter).fetchone()[0]
        query = "SELECT COUNT(*) FROM timeline_events WHERE evidence_id IN (SELECT evidence_id FROM evidence WHERE case_id = ?)" if case_id else "SELECT COUNT(*) FROM timeline_events"
        timeline = connection.execute(query, parameter).fetchone()[0]
        query = "SELECT COUNT(*) FROM correlations WHERE case_id = ?" if case_id else "SELECT COUNT(*) FROM correlations"
        correlations = connection.execute(query, parameter).fetchone()[0]
        query = "SELECT COUNT(*) FROM anomalies WHERE case_id = ?" if case_id else "SELECT COUNT(*) FROM anomalies"
        anomalies = connection.execute(query, parameter).fetchone()[0]
    return {"evidence": evidence, "files": files, "deleted": deleted, "recovered": recovered, "metadata": metadata, "timeline": timeline, "correlations": correlations, "anomalies": anomalies}
