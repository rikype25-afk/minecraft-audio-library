#!/usr/bin/env python3
"""Build a categorized Java + Bedrock audio library from downloader ZIPs.

The script preserves each edition's original relative paths and creates a
catalog plus lightweight file-integrity report. It does not modify source audio.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import zipfile
from collections import Counter
from pathlib import PurePosixPath
from pathlib import Path

JAVA_ZIP = Path("output/Minecraft_Java_Audio.zip")
BEDROCK_ZIP = Path("output/Minecraft_Bedrock_Audio.zip")
OUT = Path("output/Minecraft_Audio_Library_Complete.zip")
AUDIO_EXTS = {".ogg", ".wav", ".fsb", ".mp3", ".flac", ".m4a"}
CATEGORIES = [
    ("01_CREATURES", ("mob/", "entity/", "creature/", "zombie", "skeleton", "creeper", "spider", "villager", "warden", "enderman", "wolf", "cat", "sheep", "cow", "pig", "chicken")),
    ("02_BLOCKS_AND_ITEMS", ("block/", "blocks/", "item/", "items/", "dig.", "step.", "break.", "place.", "chest", "door", "button", "lever", "anvil", "armor", "bow", "arrow", "tool")),
    ("03_PLAYER_AND_GAMEPLAY", ("player/", "damage", "hurt", "death", "levelup", "experience", "eat", "drink", "swim", "splash", "fall", "attack", "critical", "attack")),
    ("04_AMBIENCE", ("ambient/", "environment/", "weather/", "cave", "rain", "thunder", "wind", "underwater", "nether", "end/")),
    ("05_MUSIC", ("music/", "records/", "record.", "jukebox", "music_disc")),
    ("06_UI_AND_INTERFACE", ("ui/", "gui/", "menu", "click", "toast", "button", "notification")),
]

def classify(path: str) -> str:
    p = path.lower().replace("\\", "/")
    for folder, needles in CATEGORIES:
        if any(n in p for n in needles):
            return folder
    return "07_UNCLASSIFIED_REVIEW"

def check_signature(name: str, data: bytes) -> str:
    ext = PurePosixPath(name).suffix.lower()
    if not data:
        return "empty"
    if ext == ".wav":
        return "ok" if data[:4] == b"RIFF" and data[8:12] == b"WAVE" else "signature_unconfirmed"
    if ext == ".ogg":
        return "ok" if data[:4] == b"OggS" else "signature_unconfirmed"
    if ext == ".fsb":
        return "ok" if data[:4] == b"FSB5" or data[:4] == b"FSB4" else "signature_unconfirmed"
    if ext == ".mp3":
        return "ok" if data[:3] == b"ID3" or (len(data) > 1 and data[0] == 0xFF and data[1] & 0xE0 == 0xE0) else "signature_unconfirmed"
    return "not_checked"

def main() -> None:
    missing = [str(p) for p in (JAVA_ZIP, BEDROCK_ZIP) if not p.exists()]
    if missing:
        raise SystemExit("Arsip sumber belum tersedia: " + ", ".join(missing))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    catalog = []
    issues = []
    category_counts = Counter()
    seen = set()

    with zipfile.ZipFile(OUT, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as dest:
        for edition, source_path, prefix in (
            ("Java", JAVA_ZIP, "Minecraft_Audio_Library/00_SOURCE_ARCHIVES/01_JAVA_EDITION"),
            ("Bedrock", BEDROCK_ZIP, "Minecraft_Audio_Library/00_SOURCE_ARCHIVES/02_BEDROCK_EDITION"),
        ):
            with zipfile.ZipFile(source_path) as source:
                bad = source.testzip()
                if bad:
                    raise RuntimeError(f"ZIP {source_path} rusak pada entri: {bad}")
                for info in source.infolist():
                    if info.is_dir():
                        continue
                    data = source.read(info)
                    original = info.filename.replace("\\", "/")
                    if original.lower().endswith(tuple(AUDIO_EXTS)):
                        category = classify(original)
                        ext = PurePosixPath(original).suffix.lower()
                        status = check_signature(original, data)
                        category_counts[category] += 1
                        if status in ("empty", "signature_unconfirmed"):
                            issues.append({"edition": edition, "path": original, "qa": status})
                        digest = hashlib.sha256(data).hexdigest()
                        key = (edition, digest)
                        duplicate_note = "same-content-duplicate-within-edition" if key in seen else ""
                        seen.add(key)
                        category_path = f"Minecraft_Audio_Library/{category}/{edition}/{original}"
                        dest.writestr(category_path, data)
                        catalog.append({
                            "edition": edition,
                            "category": category,
                            "file": PurePosixPath(original).name,
                            "original_path": original,
                            "format": ext.lstrip("."),
                            "bytes": len(data),
                            "sha256": digest,
                            "qa": status,
                            "duplicate_note": duplicate_note,
                        })
                    safe_path = f"{prefix}/{original}"
                    dest.writestr(safe_path, data)

        fields = ["edition", "category", "file", "original_path", "format", "bytes", "sha256", "qa", "duplicate_note"]
        csv_buffer = io.StringIO()
        writer = csv.DictWriter(csv_buffer, fieldnames=fields)
        writer.writeheader()
        writer.writerows(catalog)
        dest.writestr("Minecraft_Audio_Library/09_CATALOG/audio-catalog.csv", csv_buffer.getvalue())

        report = {
            "audio_files_cataloged": len(catalog),
            "category_counts": dict(sorted(category_counts.items())),
            "qa_issues": issues,
            "duplicate_content_count": sum(1 for item in catalog if item["duplicate_note"]),
            "notes": [
                "Original edition-relative paths are preserved under 00_SOURCE_ARCHIVES.",
                "Category labels are heuristic suggestions; verify 07_UNCLASSIFIED_REVIEW and any uncertain classification before editing.",
                "Signature checks are lightweight and do not replace decoding/playback tests in an audio editor.",
                "Bedrock input is only audio supplied by the official Bedrock Samples release, not a complete game extraction.",
                "All Minecraft audio remains subject to Mojang/Microsoft rights and applicable usage terms."
            ]
        }
        dest.writestr("Minecraft_Audio_Library/09_CATALOG/qa-report.json", json.dumps(report, indent=2, ensure_ascii=False))
        dest.writestr(
            "Minecraft_Audio_Library/README.txt",
            "MINECRAFT AUDIO LIBRARY - COMBINED EDITION\n\n"
            "Java and Bedrock source paths are preserved under 00_SOURCE_ARCHIVES.\n"
            "Use 09_CATALOG/audio-catalog.csv to filter by suggested category, edition, and format.\n"
            "Categories are heuristic; inspect 07_UNCLASSIFIED_REVIEW and test playback before production.\n"
            "Bedrock contains only audio found in the official Mojang Bedrock Samples release.\n"
            "Minecraft audio is Mojang/Microsoft intellectual property. Do not redistribute extracted game audio as a standalone pack.\n"
        )

    print(f"Created: {OUT}")
    print(f"Audio files cataloged: {len(catalog)}")
    print(f"QA issues: {len(issues)}")
