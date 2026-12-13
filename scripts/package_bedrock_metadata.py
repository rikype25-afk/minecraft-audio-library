#!/usr/bin/env python3
"""Create a metadata-only Bedrock release bundle; never include audio payloads."""
from __future__ import annotations
import hashlib
import json
import zipfile
from pathlib import Path

SOURCE = Path("output/Minecraft_Bedrock_Audio.zip")
OUT = Path("output/Minecraft_Bedrock_Metadata.zip")

def main() -> None:
    if not SOURCE.is_file():
        raise SystemExit(f"Source archive not found: {SOURCE}")
    with zipfile.ZipFile(SOURCE) as src:
        report = src.read("Bedrock/download-report.json")
        rights = src.read("Bedrock/README_RIGHTS.txt")
    report_obj = json.loads(report.decode("utf-8"))
    metadata = {
        "package": "Minecraft Bedrock Audio Metadata",
        "contains_audio_files": False,
        "source_release": report_obj.get("source_release"),
        "source_release_url": report_obj.get("source_release_url"),
        "source_archive": report_obj.get("source_archive"),
        "source_archive_url": report_obj.get("source_archive_url"),
        "files_included_in_source_sample": report_obj.get("files_included"),
        "uncompressed_audio_bytes_in_source_sample": report_obj.get("uncompressed_bytes"),
        "limitations": report_obj.get("limitations", []),
        "rights": report_obj.get("rights"),
        "note": "This release contains metadata and documentation only. No Minecraft audio payloads are included."
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUT, "w", compression=zipfile.ZIP_DEFLATED) as dst:
        dst.writestr("Minecraft_Bedrock_Metadata/download-report.json",
                     json.dumps(report_obj, indent=2, ensure_ascii=False))
        dst.writestr("Minecraft_Bedrock_Metadata/release-manifest.json",
                     json.dumps(metadata, indent=2, ensure_ascii=False))
        dst.writestr("Minecraft_Bedrock_Metadata/README_RIGHTS.txt", rights)
    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    Path("output/Minecraft_Bedrock_Metadata.sha256").write_text(
        f"{digest}  Minecraft_Bedrock_Metadata.zip\n", encoding="utf-8"
    )
    print(f"Metadata bundle: {OUT}")
    print(f"SHA256: {digest}")

if __name__ == "__main__":
    main()
