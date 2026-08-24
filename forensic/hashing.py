"""Cryptographic hashing and integrity verification."""

from hashlib import md5, sha256
from pathlib import Path


def calculate_hashes(file_path: str | Path) -> dict[str, str]:
    path = Path(file_path)
    sha256_hash = sha256()
    md5_hash = md5()
    with path.open("rb") as evidence_file:
        for chunk in iter(lambda: evidence_file.read(1024 * 1024), b""):
            sha256_hash.update(chunk)
            md5_hash.update(chunk)
    return {"SHA-256": sha256_hash.hexdigest(), "MD5": md5_hash.hexdigest()}


def verify_hash(file_path: str | Path, algorithm: str, expected_hash: str) -> bool:
    hashes = calculate_hashes(file_path)
    return hashes.get(algorithm.upper()) == expected_hash.lower()
