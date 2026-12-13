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
