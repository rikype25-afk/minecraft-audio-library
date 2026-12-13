#!/usr/bin/env python3
"""Download audio assets included in Mojang's official Bedrock Samples release.

This is a sample-pack extractor, NOT a complete extraction of the Bedrock game.
Mojang's sample repository may omit proprietary music/ambience banks.
"""
from __future__ import annotations

import hashlib
import json
import os
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath

API = "https://api.github.com/repos/Mojang/bedrock-samples/releases/latest"
OUT = Path("output")
WORK = Path("work")
SOURCE_ZIP = WORK / "bedrock-samples-full.zip"
RESULT = OUT / "Minecraft_Bedrock_Audio.zip"
AUDIO_EXTS = {".ogg", ".wav", ".fsb", ".mp3"}
METADATA_NAMES = {"sound_definitions.json", "music_definitions.json", "sounds.json"}


def fetch_json(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "minecraft-audio-library"})
    with urllib.request.urlopen(req, timeout=60) as response:
        return json.load(response)


def download(url: str, destination: Path):
    destination.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "minecraft-audio-library"})
    with urllib.request.urlopen(req, timeout=120) as response, destination.open("wb") as out:
        while True:
            chunk = response.read(1024 * 1024)
            if not chunk:
                break
            out.write(chunk)


def main():
    OUT.mkdir(exist_ok=True)
    WORK.mkdir(exist_ok=True)
    release = fetch_json(API)
    full_asset = next(
        (asset for asset in release.get("assets", [])
         if asset.get("name", "").endswith("-full.zip")),
        None,
    )
    if not full_asset:
        raise RuntimeError("Latest Mojang Bedrock Samples release has no -full.zip asset.")

    print(f"Release: {release.get('tag_name')}")
    print(f"Downloading official sample archive ({full_asset.get('size', 0)} bytes)...")
    download(full_asset["browser_download_url"], SOURCE_ZIP)

    selected = []
    total_bytes = 0
    with zipfile.ZipFile(SOURCE_ZIP) as source, zipfile.ZipFile(
        RESULT, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6
    ) as target:
        for info in source.infolist():
            if info.is_dir():
                continue
            name = info.filename.replace("\\", "/")
            parts = PurePosixPath(name).parts
            try:
                marker = parts.index("resource_pack")
            except ValueError:
                continue
            relative = PurePosixPath(*parts[marker + 1:])
            lower = relative.name.lower()
            is_sound_tree = len(relative.parts) > 1 and relative.parts[0] == "sounds"
            is_sound_metadata = lower in METADATA_NAMES and (
                relative.as_posix() == "sounds.json"
                or relative.as_posix().startswith("sounds/")
            )
            if not (is_sound_tree and (relative.suffix.lower() in AUDIO_EXTS or lower in METADATA_NAMES)
                    or is_sound_metadata):
                continue
            data = source.read(info)
            target.writestr(f"Bedrock/{relative.as_posix()}", data)
            selected.append(f"Bedrock/{relative.as_posix()}")
            total_bytes += len(data)

        report = {
            "edition": "Minecraft Bedrock Edition",
            "source_repository": "https://github.com/Mojang/bedrock-samples",
            "source_release": release.get("tag_name"),
            "source_release_url": release.get("html_url"),
            "source_archive": full_asset["name"],
            "source_archive_url": full_asset["browser_download_url"],
            "files_included": len(selected),
            "uncompressed_bytes": total_bytes,
            "included_files": selected,
            "limitations": [
                "This archive contains only audio files and sound metadata present in the official Bedrock Samples release.",
                "It is not a complete extraction of the installed Bedrock game.",
                "The sample repository does not guarantee inclusion of all vanilla audio, historical sounds, music, or ambience.",
                "Some proprietary music/ambience sound banks may be omitted."
            ],
            "rights": "Mojang AB. All rights reserved. Subject to the Minecraft EULA and applicable usage guidelines. Do not redistribute extracted audio as a standalone asset pack."
        }
        target.writestr("Bedrock/download-report.json", json.dumps(report, indent=2))
        target.writestr(
            "Bedrock/README_RIGHTS.txt",
            "Source: Mojang/bedrock-samples official release.\\n"
            "Copyright (c) Mojang AB. All rights reserved.\\n"
            "Files are subject to the Minecraft EULA and applicable usage guidelines.\\n"
            "This is not a complete Bedrock game audio dump. Music and ambience may be absent.\\n"
            "Do not redistribute extracted audio as a standalone asset pack.\\n"
        )

    if not selected:
        raise RuntimeError("No audio or sound metadata files were found in the official sample archive.")
    digest = hashlib.sha256(RESULT.read_bytes()).hexdigest()
    print(f"Included files: {len(selected)}")
    print(f"Uncompressed bytes: {total_bytes}")
    print(f"Output: {RESULT}")
    print(f"SHA256: {digest}")


if __name__ == "__main__":
    main()
