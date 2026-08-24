"""Read-only evidence acquisition helpers."""

from datetime import datetime, timezone
from pathlib import Path
import shutil

from forensic.hashing import calculate_hashes


def acquire_read_only(source: str | Path, destination: str | Path) -> dict[str, str]:
    source_path = Path(source)
    destination_path = Path(destination)
    destination_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source_path, destination_path)
    hashes = calculate_hashes(destination_path)
    return {
        "source": str(source_path),
        "destination": str(destination_path),
        "acquired_at": datetime.now(timezone.utc).isoformat(),
        **hashes,
        "write_blocker_concept": "Source treated as read-only; destination is a working copy.",
    }
