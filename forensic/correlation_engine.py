"""Explain relationships between metadata and case artifacts."""


def correlate_artifacts(metadata: dict[str, object], computer_information: str = "Church computer") -> list[dict[str, str]]:
    username = str(metadata.get("last_saved_by") or metadata.get("author") or "")
    organization = str(metadata.get("organization") or "")
    software = str(metadata.get("software") or "")
    findings = []
    if username and organization:
        findings.append({"finding": f"Username {username} appears with organization {organization}.", "explanation": "The document identity fields connect a user label to an institution, creating an investigative lead that requires corroboration.", "confidence": "Lead, not identification"})
    if software:
        findings.append({"finding": f"Document software recorded as {software}.", "explanation": "Software consistency supports that the artifact was processed by the expected document-processing workflow, but it does not identify a person.", "confidence": "Contextual"})
    if computer_information:
        findings.append({"finding": f"Possible source context: {computer_information}.", "explanation": "A computer associated with the organization is relevant because it could explain where the document was prepared, subject to independent access and user corroboration.", "confidence": "Requires corroboration"})
    return findings
