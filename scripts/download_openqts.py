#!/usr/bin/env python3
"""Download the OpenQTS dataset from its Zenodo record and verify its checksum.

Run from the repository root:
    python scripts/download_openqts.py
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from urllib.request import Request, urlopen

RECORD_ID = "21333337"
RECORD_API = f"https://zenodo.org/api/records/{RECORD_ID}"
TARGET_NAME = "OpenQTS.zip"
FALLBACK_MD5 = "1e0242223f0ee69d96a2b43c9cc8d36b"
USER_AGENT = "TangPoetry-RAG-course-project/0.2"


def fetch_json(url: str) -> dict:
    request = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(request, timeout=60) as response:
        return json.load(response)


def checksum_file(path: Path, algorithm: str) -> str:
    digest = hashlib.new(algorithm)
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description="Download and verify OpenQTS from Zenodo.")
    parser.add_argument(
        "--output-dir",
        default="data/raw/OpenQTS",
        help="Directory for the downloaded archive (default: data/raw/OpenQTS).",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Download again even if a verified archive already exists.",
    )
    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    archive_path = output_dir / TARGET_NAME
    metadata_path = output_dir / "zenodo_record_metadata.json"

    print(f"Reading Zenodo record: {RECORD_API}")
    try:
        record = fetch_json(RECORD_API)
    except Exception as exc:
        print(f"ERROR: Cannot read Zenodo record: {exc}", file=sys.stderr)
        print("You can also download the archive manually from:")
        print(f"https://zenodo.org/records/{RECORD_ID}")
        return 1

    files = record.get("files", [])
    if isinstance(files, dict):
        files = files.get("entries", [])

    entry = next(
        (item for item in files if item.get("key", "").lower() == TARGET_NAME.lower()),
        None,
    )
    if entry is None:
        print("ERROR: OpenQTS.zip was not found in the Zenodo record.", file=sys.stderr)
        print("Files reported by Zenodo:")
        for item in files:
            print(f"  - {item.get('key')}")
        return 1

    links = entry.get("links", {})
    download_url = links.get("download") or links.get("content") or links.get("self")
    if not download_url:
        print("ERROR: Zenodo did not provide a download URL.", file=sys.stderr)
        return 1

    checksum_value = entry.get("checksum", "")
    if ":" in checksum_value:
        algorithm, expected_digest = checksum_value.split(":", 1)
    else:
        algorithm, expected_digest = "md5", checksum_value

    if not expected_digest:
        algorithm, expected_digest = "md5", FALLBACK_MD5

    if archive_path.exists() and not args.force:
        actual = checksum_file(archive_path, algorithm)
        if actual.lower() == expected_digest.lower():
            print(f"Already downloaded and verified: {archive_path}")
            return 0
        print("Existing archive checksum does not match; downloading a fresh copy.")

    temporary_path = archive_path.with_suffix(archive_path.suffix + ".part")
    print(f"Downloading {TARGET_NAME} to {archive_path}")
    digest = hashlib.new(algorithm)
    bytes_written = 0

    try:
        request = Request(download_url, headers={"User-Agent": USER_AGENT})
        with urlopen(request, timeout=120) as response, temporary_path.open("wb") as output:
            while True:
                block = response.read(1024 * 1024)
                if not block:
                    break
                output.write(block)
                digest.update(block)
                bytes_written += len(block)
        actual_digest = digest.hexdigest()
        if expected_digest and actual_digest.lower() != expected_digest.lower():
            temporary_path.unlink(missing_ok=True)
            print(
                f"ERROR: Checksum mismatch. Expected {expected_digest}, got {actual_digest}",
                file=sys.stderr,
            )
            return 1
        expected_size = entry.get("size")
        if expected_size is not None and bytes_written != int(expected_size):
            temporary_path.unlink(missing_ok=True)
            print(
                f"ERROR: File size mismatch. Expected {expected_size}, got {bytes_written}",
                file=sys.stderr,
            )
            return 1
        temporary_path.replace(archive_path)
    except Exception as exc:
        temporary_path.unlink(missing_ok=True)
        print(f"ERROR: Download failed: {exc}", file=sys.stderr)
        return 1

    metadata = {
        "record_id": RECORD_ID,
        "doi": record.get("doi"),
        "record_version": record.get("versions", {}).get("index"),
        "record_title": record.get("metadata", {}).get("title"),
        "record_publication_date": record.get("metadata", {}).get("publication_date"),
        "rights": record.get("metadata", {}).get("rights"),
        "file_name": TARGET_NAME,
        "file_size_bytes": bytes_written,
        "checksum_algorithm": algorithm,
        "checksum": actual_digest,
        "downloaded_file": str(archive_path).replace("\\", "/"),
    }
    metadata_path.write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print("Download completed and checksum verified.")
    print(f"Archive: {archive_path}")
    print(f"Size: {bytes_written:,} bytes")
    print(f"{algorithm.upper()}: {actual_digest}")
    print(f"DOI: {metadata.get('doi')}")
    print(f"License/rights metadata: {metadata.get('rights')}")
    print(f"Local record metadata: {metadata_path}")
    print("Next: run python scripts/inspect_openqts_archive.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
