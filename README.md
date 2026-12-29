# Agen Analisis Kerentanan Pangan

Agen AI yang menganalisis persentase daerah rentan rawan pangan nasional (2018–2025) dan menyusun laporan berisi temuan, hipotesis, serta usulan tindak lanjut. Semua angka dihitung oleh alat Python; model bahasa hanya menarasikan hasilnya.

## Cara kerja

```
data.csv → validasi → alat analisis → pengetahuan → LLM → guardrail → laporan + jejak alat
```

1. **Validasi** (`app/tools.py`): total kabupaten/kota konsisten antar tahun, persentase cocok dengan hitung ulang, tahun berurutan.
2. **Alat analisis** (`app/tools.py`): perubahan tahunan, regresi tren linear, deteksi anomali (z-score), nilai ekstrem, proyeksi satu tahun dengan dua skenario.
3. **Pengetahuan** (`app/knowledge.py`, `app/knowledge/*.md`): butir konsep dan opsi tindak lanjut dicari dengan kata kunci, lalu disuntikkan ke prompt bersama hasil alat. Setiap butir punya id sumber `berkas#baris`.
4. **Laporan** (`app/agent.py`): model bahasa menyusun laporan lima bagian (Ringkasan, Temuan, Hipotesis, Tindak lanjut, Keterbatasan). Tanpa `LLM_API_KEY`, atau bila pemanggilan gagal, laporan dibuat dengan aturan sehingga layanan tetap menghasilkan keluaran.
5. **Guardrail** (`agent.grounded`): angka persen pada laporan model dicocokkan dengan data dan hasil alat; angka yang tidak dikenal dikembalikan di `unverified_numbers` dan ditandai di antarmuka.
6. **Jejak alat**: respons memuat keluaran setiap alat dan butir pengetahuan yang dipakai, sehingga setiap angka dapat ditelusuri.

## Struktur

```
app/
  main.py            FastAPI: GET /, POST /api/analyze, GET /healthz
  agent.py           orkestrasi, prompt, pemanggilan LLM, guardrail
  tools.py           alat analisis deterministik
  knowledge.py       pencarian butir pengetahuan
  knowledge/         basis pengetahuan (Markdown, satu butir per baris)
  data.csv           data tahunan
  static/index.html  antarmuka web
tests/test_agent.py
Dockerfile, compose.yaml
```

## Menjalankan

Dengan Docker:

```sh
docker compose up -d --build   # http://127.0.0.1:8140
```

Tanpa Docker:

```sh
python -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn app.main:app --port 8000
```

### Konfigurasi

| Variabel | Bawaan | Keterangan |
|---|---|---|
| `LLM_API_KEY` | kosong | Kunci API. Kosong berarti laporan berbasis aturan. |
| `LLM_BASE_URL` | `https://api.inferhub.dev/v1` | Endpoint kompatibel OpenAI. |
| `LLM_MODEL` | `ag/gemini-3.8-flash-high` | Model yang dipakai. |

Simpan kunci di berkas `.env` (diabaikan git), bukan di kode:

```sh
printf 'LLM_API_KEY=...\n' > .env && chmod 600 .env
```

## API

| Metode | Path | Keterangan |
|---|---|---|
| `GET` | `/` | Antarmuka web |
| `POST` | `/api/analyze` | Menjalankan analisis. Mengembalikan `mode` (`llm` atau `aturan`), `report`, `unverified_numbers`, `rows`, `trace`, `knowledge`, `data_ok` |
| `GET` | `/healthz` | Pemeriksaan kesehatan |

## Pengujian

```sh
.venv/bin/python -m pytest -q
```

Tes mencakup validasi data, nilai analisis, deteksi data rusak, laporan tanpa LLM, fallback saat LLM tidak terjangkau, dan guardrail angka.

## Penerapan

Kontainer berjalan dengan batas memori 192 MB, restart otomatis, dan port terikat ke `127.0.0.1:8140`. Untuk akses dari luar host, letakkan di belakang reverse proxy atau jaringan privat (misalnya Tailscale) karena aplikasi tidak memiliki autentikasi sendiri dan setiap pemanggilan `/api/analyze` memakai kuota kunci LLM.

## Keterbatasan

- Data hanya 8 titik tahunan tingkat nasional, tanpa data per kabupaten/kota dan tanpa variabel penjelas.
- Proyeksi bersifat indikatif (tren linear atau bertahan di nilai terakhir).
- Narasi model dapat berbeda antar-eksekusi; angka stabil karena dihitung alat.
- Basis pengetahuan ringkas dan generik; sesuaikan dengan rujukan domain resmi sebelum dipakai untuk keputusan.
