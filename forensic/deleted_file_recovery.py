"""Clearly labelled simulated deleted-file identification and recovery."""

from pathlib import Path
import shutil


def identify_deleted_files(directory: str | Path) -> list[Path]:
    root = Path(directory)
    return sorted(path for path in root.rglob("*.deleted") if path.is_file())


def recover_simulated_file(deleted_path: str | Path, output_directory: str | Path) -> Path:
    source = Path(deleted_path)
    if source.suffix.lower() != ".deleted":
        raise ValueError("Only .deleted simulated evidence markers can be recovered.")
    output = Path(output_directory)
    output.mkdir(parents=True, exist_ok=True)
    recovered = output / source.stem
    shutil.copyfile(source, recovered)
    return recovered
