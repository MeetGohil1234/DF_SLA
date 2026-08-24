"""Basic file-system examination for storage-media evidence."""

from datetime import datetime, timezone
from pathlib import Path


def examine_directory(directory: str | Path) -> list[dict[str, object]]:
    root = Path(directory)
    results = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        stat = path.stat()
        results.append(
            {
                "filename": path.name,
                "path": str(path),
                "size": stat.st_size,
                "created": datetime.fromtimestamp(stat.st_ctime, timezone.utc).isoformat(),
                "modified": datetime.fromtimestamp(stat.st_mtime, timezone.utc).isoformat(),
                "accessed": datetime.fromtimestamp(stat.st_atime, timezone.utc).isoformat(),
                "deleted_candidate": path.name.lower().endswith(".deleted"),
            }
        )
    return results
