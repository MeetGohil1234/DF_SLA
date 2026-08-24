# BTK Digital Forensics

Educational/simulated university project based strictly on the SLA 1 report.

This project does not contain or analyze the original BTK floppy disk or original forensic image. Any evidence used in later steps will be explicitly labeled **SIMULATED FORENSIC EVIDENCE**.

## Included workflow

The application demonstrates the SLA 1 workflow: evidence identification, preservation, acquisition, examination, analysis, correlation, documentation, and final reporting. It includes SQLite persistence, SHA-256 and MD5 hashing, read-only acquisition concepts, simulated deleted-file recovery, DOCX metadata extraction, timeline events, correlations, anomaly explanations, chain of custody, an audit log, and ReportLab PDF generation.

The interface exposes Dashboard, Cases, Evidence, Acquisition & Hashing, File Analysis, Deleted Files, Metadata, Timeline, Correlation, Anomalies, Chain of Custody, Investigation Log, and Final Report views.

Use the dashboard action **Create / Analyze Simulated Evidence** to generate the clearly labelled sample artifact. The sample uses `Dennis` and `Christ Lutheran Church` as simulated metadata values from the SLA 1 example. These values are an investigative lead only and do not establish a person's identity.

Autopsy, The Sleuth Kit, and ExifTool are documented as the proposed forensic tools. ExifTool is used automatically when installed; the application uses a DOCX core-properties fallback for the educational sample. FTK, EnCase, and Magnet AXIOM are not represented as tools used by the original investigators. Wireshark and Volatility are outside this project's evidence scope.

## Activate the environment on Windows

```powershell
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

The application opens the Tkinter workspace and initializes `database/forensic.db`. The generated PDF is written to `reports/`.
