# Minecraft Audio Library

Repositori untuk menyiapkan pustaka audio Minecraft bagi kebutuhan produksi animasi dan video.

## Minecraft Java Edition — downloader

Workflow **Minecraft Java Audio Downloader** mengambil objek audio `sounds/` yang tercantum pada asset index resmi Mojang, lalu mengemasnya sebagai ZIP GitHub Actions Artifact.

### Menjalankan dari Android

1. Pastikan repository diatur **Private** sebelum menjalankan downloader. Jangan simpan hasil ekstraksi audio ke Git.
2. Buka **Actions → Minecraft Java Audio Downloader → Run workflow**.
3. Isi `versions` dengan ID versi dipisahkan koma, atau kosongkan untuk rilis stabil terbaru. Contoh: `1.20.4,1.19.4,1.12.2`.
4. Pilih jumlah unduhan paralel, lalu jalankan workflow.
5. Setelah selesai, buka ringkasan workflow run dan unduh artifact **minecraft-java-audio**.
6. Ekstrak ZIP di Android menggunakan ZArchiver.

Hasil mempertahankan path `<versi>/sounds/...`. Musik, ambience, UI, mob, dan efek lain ikut terambil jika tercantum pada asset index versi tersebut.

## Batasan penting

- Workflow ini hanya untuk **Java Edition**. Bedrock memerlukan jalur sumber dan workflow terpisah.
- Tidak ada jaminan seluruh audio klasik dari semua versi lama tersedia. Hanya objek yang dirujuk indeks versi yang dipilih yang diambil.
- Proses memerlukan akses internet ke manifest, asset index, dan object server Mojang.
- Audio Minecraft adalah kekayaan intelektual Mojang/Microsoft. Jangan menganggapnya bebas royalti atau bebas redistribusi. Patuhi Minecraft Usage Guidelines dan ketentuan yang berlaku, terutama untuk video/animasi monetisasi.
- Jangan commit atau membagikan ulang arsip hasil ekstraksi. Gunakan repository Private dan batasi akses artifact.

## File utama

- `.github/workflows/minecraft-java-audio.yml` — workflow unduhan manual.
- `scripts/download_java_audio.py` — pengambil aset Java dari indeks resmi.
- `MINECRAFT_AUDIO_RIGHTS.md` — catatan hak penggunaan.

## File proyek lama

File editor video yang sudah ada sebelum repositori ini dialihkan namanya tetap dipertahankan agar tidak terhapus. File tersebut bukan bagian dari downloader Minecraft dan dapat ditinjau atau diarsipkan secara terpisah.


## Minecraft Bedrock Edition audio

Run the **Minecraft Bedrock Audio Downloader** workflow from the Actions tab. It downloads the latest official Mojang Bedrock Samples `-full.zip`, then extracts only audio files and sound metadata into an artifact named `minecraft-bedrock-audio`.

**Important limitation:** this is the audio included in the official sample release, not a complete dump of the installed Bedrock game. The sample repository is a reference set and may omit proprietary music and ambience banks, historical audio, or other vanilla assets. The archive includes a report listing exactly what was found.

Source: [Mojang/bedrock-samples releases](https://github.com/Mojang/bedrock-samples/releases). Files are subject to the Minecraft EULA; do not redistribute extracted audio as a standalone pack.
