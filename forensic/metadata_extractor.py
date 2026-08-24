"""Document metadata extraction using ExifTool when available, with DOCX fallback."""

from datetime import datetime, timezone
from pathlib import Path
import shutil
import subprocess
import xml.etree.ElementTree as ET
import zipfile


def _docx_metadata(path: Path) -> dict[str, str | int]:
    metadata: dict[str, str | int] = {"file_name": path.name, "file_type": path.suffix.lower(), "file_size": path.stat().st_size}
    if path.suffix.lower() != ".docx":
        return metadata
    with zipfile.ZipFile(path) as archive:
        root = ET.fromstring(archive.read("docProps/core.xml"))
        values = {element.tag.rsplit("}", 1)[-1]: (element.text or "") for element in root}
        metadata.update(
            {
                "author": values.get("creator", ""),
                "last_saved_by": values.get("lastModifiedBy", ""),
                "creation_timestamp": values.get("created", ""),
                "modification_timestamp": values.get("modified", ""),
                "software": "Microsoft Word",
            }
        )
    return metadata


def extract_metadata(file_path: str | Path) -> dict[str, str | int]:
    path = Path(file_path)
    executable = shutil.which("exiftool") or shutil.which("exiftool.exe")
    if executable:
        completed = subprocess.run([executable, "-j", str(path)], capture_output=True, text=True, check=True)
        import json
        values = json.loads(completed.stdout)[0]
        return {
            "file_name": values.get("FileName", path.name),
            "file_type": values.get("FileType", path.suffix.lower()),
            "author": values.get("Author", ""),
            "last_saved_by": values.get("LastModifiedBy", values.get("LastSavedBy", "")),
            "organization": values.get("Organization", ""),
            "creation_timestamp": values.get("CreateDate", ""),
            "modification_timestamp": values.get("ModifyDate", ""),
            "access_timestamp": values.get("FileAccessDate", ""),
            "software": values.get("Software", ""),
            "software_version": values.get("ApplicationVersion", ""),
            "file_size": values.get("FileSize", path.stat().st_size),
            "extraction_tool": "ExifTool",
        }
    metadata = _docx_metadata(path)
    metadata.setdefault("organization", "")
    metadata.setdefault("software_version", "")
    metadata.setdefault("access_timestamp", datetime.fromtimestamp(path.stat().st_atime, timezone.utc).isoformat())
    metadata["extraction_tool"] = "DOCX core-properties fallback (ExifTool unavailable)"
    return metadata
