"""Create clearly labelled simulated document evidence for demonstrations."""

from datetime import datetime, timezone
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile
import re


SIMULATED_LABEL = "SIMULATED FORENSIC EVIDENCE"


def create_simulated_evidence(
    root: str | Path,
    filename: str = "church_document.docx",
    last_saved_by: str = "Dennis",
    organization: str = "Christ Lutheran Church",
    software: str = "Microsoft Word",
) -> dict[str, Path | str]:
    root_path = Path(root)
    root_path.mkdir(parents=True, exist_ok=True)
    clean_name = re.sub(r"[^A-Za-z0-9_.-]", "_", filename).strip("._") or "simulated_document.docx"
    if not clean_name.lower().endswith(".docx"):
        clean_name += ".docx"
    deleted_path = root_path / f"{clean_name}.deleted"
    counter = 2
    while deleted_path.exists():
        deleted_path = root_path / f"{Path(clean_name).stem}_{counter}.docx.deleted"
        counter += 1
    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    core_xml = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"><dc:creator>{last_saved_by}</dc:creator><cp:lastModifiedBy>{last_saved_by}</cp:lastModifiedBy><cp:subject>{SIMULATED_LABEL}</cp:subject><dc:title>{organization} - {software}</dc:title><dcterms:created xsi:type="dcterms:W3CDTF">{now}</dcterms:created><dcterms:modified xsi:type="dcterms:W3CDTF">{now}</dcterms:modified></cp:coreProperties>'''
    content_types = '''<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/><Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/></Types>'''
    relationships = '''<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/></Relationships>'''
    document = '''<?xml version="1.0" encoding="UTF-8"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>SIMULATED FORENSIC EVIDENCE - educational sample only.</w:t></w:r></w:p></w:body></w:document>'''
    temp_docx = root_path / "church_document.docx"
    with ZipFile(temp_docx, "w", ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", content_types)
        archive.writestr("_rels/.rels", relationships)
        archive.writestr("word/document.xml", document)
        archive.writestr("docProps/core.xml", core_xml)
    temp_docx.replace(deleted_path)
    return {"path": deleted_path, "label": SIMULATED_LABEL, "created_at": now}
