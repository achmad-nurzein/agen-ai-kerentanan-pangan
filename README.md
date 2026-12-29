# Agen Analisis Kerentanan Pangan (FR.IA.04A — Pengembang Agen AI)

Agen yang menganalisis data persentase daerah rentan rawan pangan nasional 2018–2025 dan menyusun laporan tindak lanjut.
Jalankan: `docker compose up -d --build` → `http://127.0.0.1:8140`. Isi `LLM_API_KEY` (kunci InferHub, di `.env`; base URL `https://api.inferhub.dev/v1`) untuk laporan dengan LLM; tanpa itu laporan berbasis aturan.

## Pemetaan ke langkah tugas asesor
| Langkah (unit) | Implementasi |
|---|---|
| Prinsip keandalan (K.62AIN00.021.1) | `tools.validate` (cek total & persen), alat deterministik, fallback saat LLM gagal, `grounded()` menandai angka tak dikenal, tes `tests/` |
| Prinsip explainability (K.62AIN00.020.1) | Jejak alat tiap angka (`trace`), laporan memisahkan fakta/hipotesis/rekomendasi, UI menampilkan jejak |
| Strategi model generatif (K.62AIN00.014.1) | LLM hanya menarasikan; hitungan oleh alat (pola tool-grounded + RAG ringan), model dapat diganti lewat `LLM_MODEL` |
| Desain pengetahuan (K.62AIN00.006.2) | Basis pengetahuan `app/knowledge/*.md`: konsep, opsi tindak lanjut, aturan keandalan |
| Akuisisi pengetahuan (K.62AIN00.007.2) | Data dari Google Sheets asesor → `app/data.csv`; konsep dari materi domain, ditandai "perlu verifikasi" |
| Representasi pengetahuan (K.62AIN00.008.2) | Fakta numerik terstruktur (CSV/dict) + aturan teks per baris dengan id sumber `berkas#baris` |
| Injeksi pengetahuan (K.62AIN00.017.1) | `knowledge.retrieve()` memilih butir relevan, disuntikkan ke konteks prompt bersama hasil alat |
| Pengembangan prompt (K.62AIN00.015.1) | `agent.SYSTEM_PROMPT`: peran, aturan angka, format keluaran, batas panjang |
| Virtualisasi cloud (J.63HOS00.008.2) | Kontainer Docker di VM cloud, batas memori 192 MB |
| Kebutuhan organisasi pada layanan cloud (J.63HOS00.009.1) | Bind 127.0.0.1, rahasia lewat env, restart otomatis, healthcheck `/healthz`, akses via tunnel/reverse proxy |
| Pemasangan solusi AI (K.62AIN00.025.2) | Deploy ke server ubuntu@43.157.206.74 dengan Docker Compose |
