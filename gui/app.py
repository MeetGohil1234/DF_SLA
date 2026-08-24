"""Tkinter interface for the complete educational forensic simulation."""

from pathlib import Path
import tkinter as tk
from tkinter import messagebox

from database.database import get_connection, initialize_database
from database.repository import (
    add_evidence,
    create_case,
    dashboard_stats,
    fetch_all,
    insert_anomalies,
    insert_correlations,
    insert_hashes,
    insert_metadata,
    insert_timeline,
    record_custody,
    record_log,
    utc_now,
)
from forensic.anomaly_detector import detect_anomalies
from forensic.correlation_engine import correlate_artifacts
from forensic.deleted_file_recovery import identify_deleted_files, recover_simulated_file
from forensic.file_system import examine_directory
from forensic.hashing import calculate_hashes
from forensic.metadata_extractor import extract_metadata
from forensic.simulated_dataset import SIMULATED_LABEL, create_simulated_evidence
from forensic.timeline_engine import build_timeline
from reports.report_generator import generate_report


HYPOTHESIS = "Digital evidence and metadata associated with an electronic storage device can establish a connection between the digital artifact and the individual responsible for creating or saving it."
NAVIGATION = [
    "Dashboard", "Cases", "Evidence", "Acquisition & Hashing", "File Analysis", "Deleted Files", "Metadata", "Timeline", "Correlation", "Anomalies", "Chain of Custody", "Investigation Log", "Final Report",
]


def create_application() -> tk.Tk:
    initialize_database()
    application = tk.Tk()
    application.forensic_controller = ForensicApplication(application)
    return application


class ForensicApplication:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("BTK Digital Forensics | Simulated Investigation")
        self.root.geometry("1220x760")
        self.root.minsize(980, 620)
        self.root.configure(background="#eef2f5")
        self.current_case_id = self._ensure_case()
        self.views: dict[str, tk.Text] = {}
        self.stat_labels: dict[str, tk.Label] = {}
        self.input_fields: dict[str, tk.Entry] = {}
        self._build_layout()
        self.refresh_all()

    def _ensure_case(self) -> int:
        cases = fetch_all("cases")
        if cases:
            return int(cases[0]["case_id"])
        return create_case(
            "BTK-SIM-001",
            "Digital Forensic Investigation of the BTK Killer Case",
            "Academic simulation based on the SLA 1 report. Original evidence is unavailable.",
            HYPOTHESIS,
        )

    def _build_layout(self) -> None:
        header = tk.Frame(self.root, background="#17324d", padx=24, pady=16)
        header.pack(fill="x")
        tk.Label(header, text="BTK DIGITAL FORENSICS", background="#17324d", foreground="#ffffff", font=("Segoe UI", 18, "bold")).pack(anchor="w")
        tk.Label(header, text="SIMULATED FORENSIC EVIDENCE | Educational investigation workspace", background="#17324d", foreground="#c9d8e5", font=("Segoe UI", 10)).pack(anchor="w", pady=(4, 0))

        body = tk.Frame(self.root, background="#eef2f5")
        body.pack(fill="both", expand=True)
        sidebar = tk.Frame(body, background="#203d59", width=225, padx=10, pady=12)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        tk.Label(sidebar, text="WORKFLOW", background="#203d59", foreground="#9fb8ca", font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=8, pady=(2, 8))
        for name in NAVIGATION:
            button = tk.Button(sidebar, text=name, anchor="w", command=lambda item=name: self.show_view(item), background="#203d59", foreground="#ffffff", activebackground="#2e5878", activeforeground="#ffffff", relief="flat", padx=9, pady=5, font=("Segoe UI", 9))
            button.pack(fill="x", pady=1)
        tk.Label(sidebar, text="Read-only historical boundary\nOriginal BTK evidence unavailable", background="#203d59", foreground="#9fb8ca", justify="left", font=("Segoe UI", 8), wraplength=190).pack(side="bottom", anchor="w", padx=8, pady=8)

        self.content = tk.Frame(body, background="#eef2f5", padx=18, pady=18)
        self.content.pack(side="left", fill="both", expand=True)
        self._build_dashboard()
        for name in NAVIGATION[1:]:
            self._build_text_view(name)
        self.show_view("Dashboard")

    def _build_dashboard(self) -> None:
        frame = tk.Frame(self.content, background="#eef2f5")
        frame.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.views["Dashboard"] = frame
        tk.Label(frame, text="Investigation Dashboard", background="#eef2f5", foreground="#17324d", font=("Segoe UI", 20, "bold")).pack(anchor="w")
        tk.Label(frame, text="Current case statistics and controlled simulation actions", background="#eef2f5", foreground="#536572", font=("Segoe UI", 10)).pack(anchor="w", pady=(2, 16))
        cards = tk.Frame(frame, background="#eef2f5")
        cards.pack(fill="x")
        for key, label in (("evidence", "Evidence"), ("files", "Files Examined"), ("deleted", "Deleted Files"), ("recovered", "Recovered"), ("metadata", "Metadata"), ("timeline", "Timeline Events"), ("correlations", "Correlations"), ("anomalies", "Anomalies")):
            card = tk.Frame(cards, background="#ffffff", padx=14, pady=12, highlightbackground="#d5dee5", highlightthickness=1)
            card.pack(side="left", fill="both", expand=True, padx=(0, 8), pady=(0, 8))
            tk.Label(card, text=label, background="#ffffff", foreground="#536572", font=("Segoe UI", 9)).pack(anchor="w")
            value = tk.Label(card, text="0", background="#ffffff", foreground="#17324d", font=("Segoe UI", 19, "bold"))
            value.pack(anchor="w", pady=(4, 0))
            self.stat_labels[key] = value
        action_frame = tk.Frame(frame, background="#eef2f5")
        action_frame.pack(fill="x", pady=(14, 8))
        tk.Button(action_frame, text="Analyze Entered Evidence", command=self.run_simulation, background="#1f6f78", foreground="#ffffff", activebackground="#185a62", relief="flat", padx=14, pady=9).pack(side="left")
        tk.Button(action_frame, text="Generate Final PDF Report", command=self.create_report, background="#17324d", foreground="#ffffff", activebackground="#2e5878", relief="flat", padx=14, pady=9).pack(side="left", padx=8)
        input_frame = tk.LabelFrame(frame, text="Simulated evidence input", background="#eef2f5", foreground="#17324d", padx=12, pady=8, font=("Segoe UI", 10, "bold"))
        input_frame.pack(fill="x", pady=(8, 0))
        fields = (("filename", "Document filename", "church_document.docx"), ("last_saved_by", "Last Saved By / Username", "Dennis"), ("organization", "Organization", "Christ Lutheran Church"), ("software", "Software", "Microsoft Word"), ("computer", "Possible source computer", "Church computer"), ("examiner", "Examiner", "University Examiner"))
        for index, (key, label, default) in enumerate(fields):
            row, column = divmod(index, 3)
            tk.Label(input_frame, text=label, background="#eef2f5", foreground="#536572", font=("Segoe UI", 9)).grid(row=row * 2, column=column, sticky="w", padx=6, pady=(2, 0))
            entry = tk.Entry(input_frame, width=28)
            entry.insert(0, default)
            entry.grid(row=row * 2 + 1, column=column, sticky="ew", padx=6, pady=(0, 6))
            self.input_fields[key] = entry
        for column in range(3):
            input_frame.columnconfigure(column, weight=1)
        self.dashboard_message = tk.Label(frame, text="", background="#eef2f5", foreground="#364653", justify="left", anchor="w", wraplength=900)
        self.dashboard_message.pack(fill="x", pady=12)

    def _build_text_view(self, name: str) -> None:
        frame = tk.Frame(self.content, background="#eef2f5")
        frame.place(relx=0, rely=0, relwidth=1, relheight=1)
        tk.Label(frame, text=name, background="#eef2f5", foreground="#17324d", font=("Segoe UI", 20, "bold")).pack(anchor="w")
        text = tk.Text(frame, wrap="word", background="#ffffff", foreground="#263744", relief="flat", padx=14, pady=14, font=("Consolas", 10))
        text.pack(fill="both", expand=True, pady=(12, 0))
        self.views[name] = text

    def show_view(self, name: str) -> None:
        for view in self.views.values():
            if isinstance(view, tk.Frame):
                view.place_forget()
            else:
                view.master.place_forget()
        view = self.views[name]
        if isinstance(view, tk.Frame):
            view.place(relx=0, rely=0, relwidth=1, relheight=1)
        else:
            view.master.place(relx=0, rely=0, relwidth=1, relheight=1)

    def _write_view(self, name: str, content: str) -> None:
        view = self.views[name]
        if not isinstance(view, tk.Text):
            return
        view.delete("1.0", "end")
        view.insert("1.0", content)
        view.configure(state="disabled")

    def refresh_all(self) -> None:
        stats = dashboard_stats(self.current_case_id)
        for key, value in stats.items():
            self.stat_labels[key].configure(text=str(value))
        labels = {"Cases": "cases", "Evidence": "evidence", "Metadata": "metadata", "Timeline": "timeline_events", "Correlation": "correlations", "Anomalies": "anomalies", "Chain of Custody": "chain_of_custody", "Investigation Log": "investigation_log", "Acquisition & Hashing": "hash_records", "Final Report": "reports"}
        for view_name, table in labels.items():
            rows = fetch_all(table)
            self._write_view(view_name, self._format_rows(rows) if rows else "No records yet. Use the dashboard simulation action to populate this view.")
        self._write_view("File Analysis", self._format_rows(examine_directory(Path("evidence"))) or "No evidence files yet.")
        deleted = identify_deleted_files(Path("evidence"))
        self._write_view("Deleted Files", "\n".join(f"SIMULATED deleted candidate: {path}" for path in deleted) or "No simulated deleted-file candidates yet.")

    @staticmethod
    def _format_rows(rows: list[dict]) -> str:
        blocks = []
        for row in rows:
            blocks.append("\n".join(f"{key}: {value}" for key, value in row.items()))
        return "\n\n".join(blocks)

    def run_simulation(self) -> None:
        inputs = {key: entry.get().strip() for key, entry in self.input_fields.items()}
        required = {"filename": "Document filename", "last_saved_by": "Last Saved By / Username", "organization": "Organization", "software": "Software", "examiner": "Examiner"}
        missing = [label for key, label in required.items() if not inputs[key]]
        if missing:
            messagebox.showwarning("Missing input", "Please enter: " + ", ".join(missing))
            return
        sample_root = Path("evidence") / "simulated"
        generated = create_simulated_evidence(sample_root, inputs["filename"], inputs["last_saved_by"], inputs["organization"], inputs["software"])
        deleted_path = Path(generated["path"])
        recovered = recover_simulated_file(deleted_path, sample_root / "recovered")
        values = extract_metadata(recovered)
        values.update({"last_saved_by": inputs["last_saved_by"], "author": inputs["last_saved_by"], "organization": inputs["organization"], "software": inputs["software"]})
        evidence_number = f"E{len(fetch_all('evidence')) + 1:03d}"
        evidence_id = add_evidence(self.current_case_id, evidence_number, "1.44 MB floppy disk document artifact", recovered.name, f"{SIMULATED_LABEL}; recovered from a generated .deleted marker.", inputs["examiner"])
        with get_connection() as connection:
            connection.execute("UPDATE evidence SET status = 'Recovered - Simulated' WHERE evidence_id = ?", (evidence_id,))
        hashes = calculate_hashes(recovered)
        insert_hashes(evidence_id, hashes)
        insert_metadata(evidence_id, values)
        timeline = build_timeline(recovered, values, str(generated["created_at"]))
        insert_timeline(evidence_id, timeline)
        correlations = correlate_artifacts(values, inputs["computer"])
        insert_correlations(self.current_case_id, evidence_id, correlations)
        anomalies = detect_anomalies(values, timeline)
        insert_anomalies(self.current_case_id, evidence_id, anomalies)
        record_custody(evidence_id, inputs["examiner"], "Working copy acquired", "Preserve original as read-only", "Simulated source", "Analysis workspace", hashes["SHA-256"])
        record_log(self.current_case_id, inputs["examiner"], "Evidence Added", "System", "Success", SIMULATED_LABEL, evidence_id)
        record_log(self.current_case_id, inputs["examiner"], "SHA-256 and MD5 Calculated", "hashlib", "Success", "Integrity values stored.", evidence_id)
        record_log(self.current_case_id, inputs["examiner"], "Metadata Extracted", values["extraction_tool"], "Success", f"{inputs['last_saved_by']} and organization are an investigative lead only.", evidence_id)
        record_log(self.current_case_id, inputs["examiner"], "Timeline, correlation, and anomaly analysis", "Simulation Engine", "Success", "Historical BTK evidence was not analyzed.", evidence_id)
        self.dashboard_message.configure(text=f"Input processed successfully. {SIMULATED_LABEL} was created, recovered, hashed, analyzed, correlated, logged, and placed in chain of custody.\nInput: {inputs['last_saved_by']} | {inputs['organization']} | {inputs['software']}\nSHA-256: {hashes['SHA-256']}")
        self.refresh_all()

    def create_report(self) -> None:
        path = Path("reports") / "btk_simulated_forensic_report.pdf"
        try:
            generate_report(self.current_case_id, path)
            with get_connection() as connection:
                connection.execute("INSERT INTO reports (case_id, report_path, generated_at, generated_by, status) VALUES (?, ?, ?, ?, ?)", (self.current_case_id, str(path), utc_now(), "University Examiner", "Complete"))
            self.refresh_all()
            self.dashboard_message.configure(text=f"Final simulated forensic PDF report generated at {path}")
            messagebox.showinfo("Report Generated", f"Report created:\n{path}")
        except Exception as error:
            messagebox.showerror("Report Error", str(error))
