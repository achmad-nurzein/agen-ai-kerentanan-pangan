"""Alat analisis deterministik. Semua angka laporan berasal dari sini, bukan dari model."""
import csv
from pathlib import Path

DATA = Path(__file__).parent / "data.csv"


def load() -> list[dict]:
    with DATA.open() as f:
        return [{"tahun": int(r["tahun"]), "tidak_rentan": int(r["tidak_rentan"]),
                 "rentan": int(r["rentan"]), "persen": float(r["persen_rentan"])} for r in csv.DictReader(f)]


def validate(rows: list[dict]) -> dict:
    """Keandalan: periksa total konsisten dan persen sesuai hitungan ulang."""
    issues, totals = [], set()
    for r in rows:
        total = r["tidak_rentan"] + r["rentan"]
        totals.add(total)
        calc = round(r["rentan"] / total * 100, 2)
        if abs(calc - r["persen"]) > 0.01:
            issues.append(f"{r['tahun']}: persen tercatat {r['persen']} != hitung {calc}")
    if len(totals) > 1:
        issues.append(f"Total kabupaten/kota berubah antar tahun: {sorted(totals)}")
    years = [r["tahun"] for r in rows]
    if years != list(range(years[0], years[0] + len(years))):
        issues.append("Tahun tidak berurutan atau ada tahun hilang")
    return {"ok": not issues, "issues": issues, "rows": len(rows), "total_wilayah": sorted(totals)}


def yoy(rows: list[dict]) -> list[dict]:
    out = []
    for a, b in zip(rows, rows[1:]):
        out.append({"dari": a["tahun"], "ke": b["tahun"], "delta_pp": round(b["persen"] - a["persen"], 2),
                    "delta_daerah": b["rentan"] - a["rentan"]})
    return out


def trend(rows: list[dict]) -> dict:
    """Regresi linear sederhana persen ~ tahun (kuadrat terkecil)."""
    xs, ys = [r["tahun"] for r in rows], [r["persen"] for r in rows]
    n, mx, my = len(xs), sum(xs) / len(xs), sum(ys) / len(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    icpt = my - slope * mx
    ss_tot = sum((y - my) ** 2 for y in ys)
    ss_res = sum((y - (icpt + slope * x)) ** 2 for x, y in zip(xs, ys))
    return {"slope_pp_per_tahun": round(slope, 3), "intercept": round(icpt, 3),
            "r2": round(1 - ss_res / ss_tot, 3) if ss_tot else None, "n": n}


def anomalies(rows: list[dict]) -> list[dict]:
    """Tandai perubahan tahunan yang menyimpang (> 1,5 simpangan baku dari rata-rata perubahan)."""
    d = yoy(rows)
    vals = [x["delta_pp"] for x in d]
    m = sum(vals) / len(vals)
    sd = (sum((v - m) ** 2 for v in vals) / (len(vals) - 1)) ** 0.5
    return [{**x, "z": round((x["delta_pp"] - m) / sd, 2)} for x in d if sd and abs((x["delta_pp"] - m) / sd) > 1.5]


def extremes(rows: list[dict]) -> dict:
    lo, hi = min(rows, key=lambda r: r["persen"]), max(rows, key=lambda r: r["persen"])
    return {"terendah": {"tahun": lo["tahun"], "persen": lo["persen"], "daerah": lo["rentan"]},
            "tertinggi": {"tahun": hi["tahun"], "persen": hi["persen"], "daerah": hi["rentan"]}}


def forecast(rows: list[dict]) -> dict:
    """Proyeksi indikatif satu tahun ke depan; dua skenario agar tidak menyesatkan."""
    t = trend(rows)
    nxt = rows[-1]["tahun"] + 1
    return {"tahun": nxt,
            "skenario_tren_linear": round(t["intercept"] + t["slope_pp_per_tahun"] * nxt, 2),
            "skenario_bertahan": rows[-1]["persen"],
            "catatan": "Indikatif: hanya 8 titik data, tanpa variabel penjelas."}


TOOLS = {"validate": validate, "yoy": yoy, "trend": trend, "anomalies": anomalies,
         "extremes": extremes, "forecast": forecast}
