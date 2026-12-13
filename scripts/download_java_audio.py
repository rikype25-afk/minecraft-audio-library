#!/usr/bin/env python3
"""Download Minecraft Java sound objects referenced by official Mojang asset indexes.

This retrieves only files listed in selected version asset indexes. It does not
download the game or bypass authentication. Respect Mojang/Microsoft usage terms.
"""
from __future__ import annotations

import concurrent.futures
import json
import os
import re
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

MANIFEST_URL = "https://piston-meta.mojang.com/mc/game/version_manifest_v2.json"
OBJECT_BASE = "https://resources.download.minecraft.net"
ROOT = Path("work/minecraft_java_audio")
OUT = Path("output")
USER_AGENT = "Minecraft-Audio-Library/1.0"


def get_json(url: str) -> dict:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=45) as response:
        return json.loads(response.read().decode("utf-8"))


def get_bytes(url: str, retries: int = 4) -> bytes:
    last_error = None
    for attempt in range(retries):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(request, timeout=60) as response:
                return response.read()
        except (urllib.error.URLError, TimeoutError) as error:
            last_error = error
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"Download gagal setelah {retries} percobaan: {url}: {last_error}")


def validate_version(value: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9._-]+", value):
        raise ValueError(f"ID versi tidak valid: {value!r}")
    return value


def main() -> None:
    requested = [item.strip() for item in os.getenv("MC_VERSIONS", "").split(",") if item.strip()]
    workers = max(1, min(12, int(os.getenv("MAX_WORKERS", "8"))))
    manifest = get_json(MANIFEST_URL)
    available = {item["id"]: item for item in manifest["versions"]}

    if not requested:
        requested = [manifest["latest"]["release"]]
    requested = [validate_version(version) for version in requested]

    missing = [version for version in requested if version not in available]
    if missing:
        raise SystemExit(
            "Versi tidak ditemukan pada manifest Mojang: " + ", ".join(missing)
        )

    ROOT.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    tasks = []
    reports = []

    for version in requested:
        metadata = get_json(available[version]["url"])
        asset_index = metadata.get("assetIndex")
        if not asset_index or not asset_index.get("url"):
            reports.append({"version": version, "status": "skipped", "reason": "assetIndex tidak tersedia"})
            continue

        index = get_json(asset_index["url"])
        selected = []
        for logical_path, item in index.get("objects", {}).items():
            if logical_path.startswith("minecraft/sounds/"):
                selected.append((version, logical_path, item["hash"]))

        reports.append({
            "version": version,
            "asset_index": asset_index.get("id"),
            "matched_prefix": "minecraft/sounds/",
            "sound_objects": len(selected),
            "status": "queued" if selected else "no_sound_objects",
        })
        tasks.extend(selected)
        print(f"[{version}] {len(selected)} objek audio")

    if not tasks:
        raise SystemExit(
            "Tidak ada objek audio yang cocok dengan awalan 'minecraft/sounds/' "
            "pada versi yang dipilih. Arsip tidak dibuat. Periksa manifest dan asset index."
        )

    def download_one(task: tuple[str, str, str]) -> tuple[bool, dict]:
        version, logical_path, digest = task
        archive_path = logical_path.removeprefix("minecraft/")
        destination = ROOT / version / archive_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        if destination.exists() and destination.stat().st_size:
            return True, {"version": version, "path": logical_path, "status": "cached"}
        url = f"{OBJECT_BASE}/{digest[:2]}/{digest}"
        try:
            destination.write_bytes(get_bytes(url))
            return True, {"version": version, "path": logical_path, "status": "downloaded"}
        except Exception as error:
            return False, {"version": version, "path": logical_path, "error": str(error)}

    failures = []
    successful_downloads = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as executor:
        futures = [executor.submit(download_one, task) for task in tasks]
        for number, future in enumerate(concurrent.futures.as_completed(futures), start=1):
            success, result = future.result()
            if success:
                successful_downloads += 1
            else:
                failures.append(result)
            if number % 100 == 0 or number == len(futures):
                print(f"Progress: {number}/{len(futures)}")

    if successful_downloads == 0:
        raise SystemExit(
            "Semua unduhan audio gagal dan tidak ada file audio yang berhasil disimpan. "
            "Arsip tidak dibuat; periksa koneksi dan asset CDN Mojang."
        )

    report = {
        "source": "Mojang Java version manifest and asset indexes",
        "requested_versions": requested,
        "versions": reports,
        "total_sound_objects": len(tasks),
        "failed_downloads": failures,
        "note": "Audio klasik hanya tersedia jika dirujuk oleh asset index versi yang dipilih.",
    }
    (ROOT / "download-report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    archive = OUT / "Minecraft_Java_Audio.zip"
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as bundle:
        for file in ROOT.rglob("*"):
            if file.is_file():
                bundle.write(file, file.relative_to(ROOT.parent))
        bundle.writestr(
            "README_PERSONAL_USE.txt",
            "Minecraft Java audio downloaded from Mojang asset indexes.\n"
            "Audio remains Mojang/Microsoft intellectual property.\n"
            "Do not redistribute extracted game assets or publish this archive.\n"
            "Some historical sounds may be absent from selected asset indexes.\n",
        )

    print(f"Arsip dibuat: {archive}")
    print(f"Objek: {len(tasks)} | gagal: {len(failures)}")
    if failures:
        print("Sebagian unduhan gagal; periksa download-report.json dalam arsip.")


if __name__ == "__main__":
    main()
