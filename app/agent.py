"""Agen: menjalankan alat, menyuntikkan pengetahuan, lalu menyusun laporan (LLM bila ada, aturan bila tidak)."""
import os

import httpx

from . import knowledge, tools

SYSTEM_PROMPT = """Anda analis data kebijakan pangan. Tulis laporan presentasi berbahasa Indonesia.
Aturan: (1) pakai HANYA angka pada HASIL ALAT; (2) setiap temuan menyebut tahun dan nilai; (3) pisahkan fakta, hipotesis,
dan rekomendasi; (4) jangan menyatakan sebab-akibat; (5) beri keterbatasan data; (6) format: judul bagian
memakai "## " (Ringkasan, Temuan, Hipotesis, Tindak lanjut, Keterbatasan), butir memakai "- ", tanpa tanda ** dan tanpa
LaTeX; (7) hipotesis hanya yang bisa ditarik dari angka HASIL ALAT, diawali kata "Mungkin", dan jangan mengklaim pola
per daerah karena data per daerah tidak ada. Maksimal 350 kata."""


def run_tools() -> dict:
    rows = tools.load()
    trace = []
    results = {}
    for name in ["validate", "yoy", "trend", "anomalies", "extremes", "forecast"]:
        results[name] = tools.TOOLS[name](rows)
        trace.append({"tool": name, "output": results[name]})
    return {"rows": rows, "results": results, "trace": trace}


def rule_report(rows: list[dict], r: dict) -> str:
    ex, tr, fc = r["extremes"], r["trend"], r["forecast"]
    last = rows[-1]
    an = r["anomalies"]
    jump = max(r["yoy"], key=lambda x: x["delta_pp"])
    lines = [
        "## Ringkasan",
        f"Persentase daerah rentan rawan pangan turun dari {rows[0]['persen']}% ({rows[0]['tahun']}) ke titik terendah "
        f"{ex['terendah']['persen']}% ({ex['terendah']['tahun']}), lalu naik menjadi {last['persen']}% ({last['tahun']}).",
        "## Temuan (fakta)",
        f"- Kenaikan tahunan terbesar: {jump['dari']}→{jump['ke']} sebesar +{jump['delta_pp']} pp (+{jump['delta_daerah']} daerah).",
        f"- Tren linear 2018–2025: {tr['slope_pp_per_tahun']} pp/tahun (R²={tr['r2']}), sehingga garis tren sendiri menyembunyikan lonjakan terakhir.",
        f"- Anomali statistik: " + (", ".join(f"{a['dari']}→{a['ke']} (z={a['z']})" for a in an) or "tidak ada") + ".",
        "## Hipotesis (perlu diuji)",
        "- Lonjakan 2025 mungkin dari perubahan kategori sejumlah kabupaten/kota, atau perubahan metode/indikator penilaian; belum dapat dipastikan dari data nasional.",
        "## Tindak lanjut",
        "- Audit data 2025 dan petakan kabupaten/kota yang berpindah dari tidak rentan ke rentan.",
        "- Bandingkan indikator penyusun antara 2024 dan 2025 untuk daerah yang berpindah.",
        "- Prioritaskan daerah yang rentan berulang; pasang ambang peringatan dini untuk kenaikan tahunan > 2 pp.",
        f"- Proyeksi 2026 (indikatif): {fc['skenario_bertahan']}% bila bertahan, {fc['skenario_tren_linear']}% bila mengikuti tren linear.",
        "## Keterbatasan",
        "Hanya 8 titik tahunan tingkat nasional, tanpa data per daerah dan tanpa variabel penjelas.",
    ]
    return "\n".join(lines)


def llm_report(context: str) -> str | None:
    key = os.getenv("LLM_API_KEY")
    if not key:
        return None
    base = os.getenv("LLM_BASE_URL", "https://api.inferhub.dev/v1")
    model = os.getenv("LLM_MODEL", "ag/gemini-3.8-flash-high")
    try:
        r = httpx.post(f"{base}/chat/completions", headers={"Authorization": f"Bearer {key}"}, timeout=60,
                       json={"model": model, "temperature": 0.2, "max_tokens": 900,
                             "messages": [{"role": "system", "content": SYSTEM_PROMPT},
                                          {"role": "user", "content": context}]})
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]
    except Exception:
        return None  # keandalan: gagal LLM tidak menggagalkan laporan


def grounded(report: str, rows: list[dict], results: dict | None = None) -> list[str]:
    """Guardrail: angka persen pada laporan LLM harus ada di data atau hasil alat; kembalikan yang tidak dikenali."""
    import re
    def norm(v) -> str:
        return f"{float(v):.2f}".rstrip("0").rstrip(".")
    allowed = {norm(r["persen"]) for r in rows}
    allowed |= {norm(v) for v in re.findall(r"\d+\.\d+", str(results or ""))}
    return sorted({m for m in re.findall(r"\d+[.,]\d+(?=\s*%)", report) if norm(m.replace(",", ".")) not in allowed})


def analyze() -> dict:
    ctx = run_tools()
    rows, res = ctx["rows"], ctx["results"]
    kb = knowledge.retrieve("tindak lanjut kenaikan tren rentan keandalan proyeksi daerah")
    context = f"HASIL ALAT: {res}\n\nPENGETAHUAN: " + " | ".join(c["text"] for c in kb)
    text = llm_report(context)
    mode, warnings = "llm", []
    if text:
        # nilai persen turunan (mis. selisih) wajar tak ada di data; hanya tandai untuk ditinjau
        warnings = grounded(text, rows, res)
    if not text:
        text, mode = rule_report(rows, res), "aturan"
    return {"mode": mode, "report": text, "unverified_numbers": warnings, "rows": rows,
            "trace": ctx["trace"], "knowledge": kb, "data_ok": res["validate"]["ok"]}
