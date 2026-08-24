"""SQLite database setup for the simulated forensic investigation."""

from pathlib import Path
import sqlite3


DATABASE_PATH = Path(__file__).with_name("forensic.db")


SCHEMA = """
CREATE TABLE IF NOT EXISTS cases (
    case_id INTEGER PRIMARY KEY AUTOINCREMENT,
    case_number TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL,
    description TEXT,
    hypothesis TEXT,
    status TEXT NOT NULL DEFAULT 'Open',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS evidence (
    evidence_id INTEGER PRIMARY KEY AUTOINCREMENT,
    case_id INTEGER NOT NULL,
    evidence_number TEXT NOT NULL UNIQUE,
    evidence_type TEXT NOT NULL,
    filename TEXT NOT NULL,
    description TEXT,
    acquisition_datetime TEXT,
    examiner TEXT,
    status TEXT NOT NULL DEFAULT 'Registered',
    is_simulated INTEGER NOT NULL DEFAULT 1 CHECK (is_simulated IN (0, 1)),
    FOREIGN KEY (case_id) REFERENCES cases(case_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS hash_records (
    hash_id INTEGER PRIMARY KEY AUTOINCREMENT,
    evidence_id INTEGER NOT NULL,
    algorithm TEXT NOT NULL CHECK (algorithm IN ('SHA-256', 'MD5')),
    hash_value TEXT NOT NULL,
    calculated_at TEXT NOT NULL,
    verification_status TEXT,
    FOREIGN KEY (evidence_id) REFERENCES evidence(evidence_id) ON DELETE CASCADE,
    UNIQUE (evidence_id, algorithm, hash_value)
);

CREATE TABLE IF NOT EXISTS metadata (
    metadata_id INTEGER PRIMARY KEY AUTOINCREMENT,
    evidence_id INTEGER NOT NULL,
    file_name TEXT,
    file_type TEXT,
    author TEXT,
    last_saved_by TEXT,
    organization TEXT,
    creation_timestamp TEXT,
    modification_timestamp TEXT,
    access_timestamp TEXT,
    software TEXT,
    software_version TEXT,
    file_size INTEGER,
    extracted_at TEXT NOT NULL,
    extraction_tool TEXT,
    FOREIGN KEY (evidence_id) REFERENCES evidence(evidence_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS timeline_events (
    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
    evidence_id INTEGER,
    event_type TEXT NOT NULL,
    event_timestamp TEXT NOT NULL,
    description TEXT,
    source TEXT,
    FOREIGN KEY (evidence_id) REFERENCES evidence(evidence_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS correlations (
    correlation_id INTEGER PRIMARY KEY AUTOINCREMENT,
    case_id INTEGER NOT NULL,
    evidence_id INTEGER,
    finding TEXT NOT NULL,
    relationship_explanation TEXT NOT NULL,
    confidence TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY (case_id) REFERENCES cases(case_id) ON DELETE CASCADE,
    FOREIGN KEY (evidence_id) REFERENCES evidence(evidence_id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS anomalies (
    anomaly_id INTEGER PRIMARY KEY AUTOINCREMENT,
    case_id INTEGER NOT NULL,
    evidence_id INTEGER,
    anomaly_type TEXT NOT NULL,
    description TEXT NOT NULL,
    significance TEXT NOT NULL,
    severity TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY (case_id) REFERENCES cases(case_id) ON DELETE CASCADE,
    FOREIGN KEY (evidence_id) REFERENCES evidence(evidence_id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS investigation_log (
    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    case_id INTEGER NOT NULL,
    logged_at TEXT NOT NULL,
    examiner TEXT NOT NULL,
    action TEXT NOT NULL,
    evidence_id INTEGER,
    tool TEXT NOT NULL,
    result TEXT NOT NULL,
    notes TEXT,
    FOREIGN KEY (case_id) REFERENCES cases(case_id) ON DELETE CASCADE,
    FOREIGN KEY (evidence_id) REFERENCES evidence(evidence_id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS chain_of_custody (
    custody_id INTEGER PRIMARY KEY AUTOINCREMENT,
    evidence_id INTEGER NOT NULL,
    handled_by TEXT NOT NULL,
    handled_at TEXT NOT NULL,
    action TEXT NOT NULL,
    reason TEXT NOT NULL,
    transfer_from TEXT,
    transfer_to TEXT,
    integrity_hash TEXT,
    FOREIGN KEY (evidence_id) REFERENCES evidence(evidence_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS reports (
    report_id INTEGER PRIMARY KEY AUTOINCREMENT,
    case_id INTEGER NOT NULL,
    report_path TEXT,
    generated_at TEXT NOT NULL,
    generated_by TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'Draft',
    FOREIGN KEY (case_id) REFERENCES cases(case_id) ON DELETE CASCADE
);
"""


def get_connection() -> sqlite3.Connection:
    """Open the project database with foreign-key checks enabled."""
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database() -> None:
    """Create the forensic schema if it does not already exist."""
    with get_connection() as connection:
        connection.executescript(SCHEMA)


if __name__ == "__main__":
    initialize_database()
    print(f"Database initialized: {DATABASE_PATH}")
