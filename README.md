# Minecraft Audio Library

Pustaka kerja audio Minecraft untuk kebutuhan editing video dan produksi animasi. Repository ini menyimpan **skrip dan workflow**, bukan file audio hasil ekstraksi.

## Build gabungan Java + Bedrock

Workflow **Minecraft Audio Library Builder** menjalankan tiga langkah secara berurutan:

1. Mengunduh audio Java dari asset index resmi Mojang.
2. Mengambil audio yang tersedia di rilis resmi Mojang Bedrock Samples.
3. Membuat satu ZIP gabungan, salinan kategori, katalog CSV, dan laporan QA ringan.

### Menjalankan dari Android

1. Buka [Minecraft Audio Library Builder](https://github.com/rikype25-afk/minecraft-audio-library/actions/workflows/minecraft-audio-library.yml).
2. Tekan **Run workflow**.
3. Isi `java_versions` dengan ID versi Java dipisahkan koma, atau kosongkan untuk rilis stabil terbaru. Contoh: `1.21.11,1.20.4,1.12.2`. Pastikan ID versi memang tersedia di manifest Mojang.
4. Pilih jumlah unduhan paralel.
5. Jalankan workflow dan tunggu sampai status **Success**.
6. Buka ringkasan run, lalu unduh artifact **minecraft-audio-library-complete**.
7. Ekstrak ZIP di Android menggunakan ZArchiver.

**Catatan:** Builder mengunduh ulang sumber Java dan Bedrock pada setiap proses. Jika sebelumnya Anda mengunduh beberapa versi Java, masukkan kembali semua ID versi yang ingin disertakan.

## Struktur ZIP gabungan

```text
Minecraft_Audio_Library/
├── 00_SOURCE_ARCHIVES/
│   ├── 01_JAVA_EDITION/
│   └── 02_BEDROCK_EDITION/
├── 01_CREATURES/
├── 02_BLOCKS_AND_ITEMS/
├── 03_PLAYER_AND_GAMEPLAY/
├── 04_AMBIENCE/
├── 05_MUSIC/
├── 06_UI_AND_INTERFACE/
├── 07_UNCLASSIFIED_REVIEW/
└── 09_CATALOG/
    ├── audio-catalog.csv
    └── qa-report.json
```

Folder kategori merupakan pengelompokan otomatis berdasarkan nama/path file. Klasifikasi ini bersifat perkiraan; periksa folder `07_UNCLASSIFIED_REVIEW` dan cocokkan suara sebelum digunakan. Folder `00_SOURCE_ARCHIVES` mempertahankan path sumber asli.

## Pemeriksaan kualitas

Builder melakukan pemeriksaan integritas ZIP, ukuran file, hash SHA-256, pemeriksaan signature dasar untuk format audio yang dikenal, dan pencatatan kemungkinan file duplikat. Pemeriksaan ini **bukan** pengujian playback/decoding penuh; dengarkan sampel di aplikasi audio sebelum produksi.

## Batasan sumber

- **Java:** hanya mengambil file `sounds/` yang dirujuk oleh asset index versi Java yang dipilih. Audio historis yang tidak dirujuk indeks tersebut tidak otomatis tersedia.
- **Bedrock:** hanya mengambil audio yang tersedia dalam rilis resmi [Mojang Bedrock Samples](https://github.com/Mojang/bedrock-samples). Ini bukan ekstraksi lengkap game Bedrock; musik, ambience, audio historis, atau bank audio tertentu dapat tidak tersedia.
- Workflow memerlukan koneksi internet ke layanan resmi Mojang dan GitHub.

## Hak penggunaan dan repository publik

Repository ini sengaja **Public** sesuai pilihan pemilik. Hanya kode workflow, skrip, dokumentasi, dan metadata proyek yang disimpan di Git. Hasil ekstraksi audio disimpan sebagai GitHub Actions Artifact sementara, bukan di-commit ke repository.

Audio Minecraft tetap merupakan kekayaan intelektual Mojang/Microsoft dan tunduk pada Minecraft EULA serta pedoman penggunaan yang berlaku. Jangan menganggap audio bebas royalti atau bebas redistribusi, dan jangan membagikan ulang arsip ekstraksi sebagai paket aset mandiri. Periksa ketentuan resmi sebelum penggunaan komersial atau monetisasi.

## Bedrock Audio Release

The Bedrock workflow creates a metadata-only GitHub Release. It downloads the official Mojang Bedrock Samples archive temporarily on the GitHub runner, extracts the inventory/report, and publishes only metadata plus a SHA-256 checksum. No audio payload is attached to the Release.

Run **Minecraft Bedrock Audio Metadata Release** from Actions. A release named `Minecraft Bedrock Audio Metadata N` is created with tag `bedrock-metadata-N`. Its assets are:
- `Minecraft_Bedrock_Metadata.zip` — source release report, manifest, limitations, and rights notice only.
- `Minecraft_Bedrock_Metadata.sha256` — checksum for the metadata ZIP.

The temporary source audio archive is not uploaded as an Actions artifact or attached to the Release. Because this repository is Public, do not add extracted audio to Releases, commits, Pages, or publicly downloadable Actions artifacts. The combined builder workflow still creates an audio-containing ZIP artifact; do not run that workflow in this public repository if the intention is to keep extracted audio unpublished.

## File utama

- `.github/workflows/minecraft-audio-library.yml` — builder gabungan.
- `.github/workflows/minecraft-java-audio.yml` — downloader Java terpisah.
- `.github/workflows/minecraft-bedrock-audio.yml` — downloader sampel Bedrock terpisah.
- `scripts/download_java_audio.py` — downloader Java.
- `scripts/download_bedrock_audio.py` — extractor sampel audio Bedrock.
- `scripts/build_unified_library.py` — pengelompokan, katalog, dan QA ringan.
- `MINECRAFT_AUDIO_RIGHTS.md` — catatan hak penggunaan.
