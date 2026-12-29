const pptxgen = require("pptxgenjs");
const pres = new pptxgen();
pres.layout = "LAYOUT_16x9";
pres.title = "Agen Analisis Kerentanan Pangan"; pres.author = "Asesi";
const D = "14342B", M = "2F6B4F", A = "E0A526", L = "F4F7F2", T = "1B2A24", G = "5E6B64";
const F = { head: "Cambria", body: "Calibri" };
const shadow = () => ({ type: "outer", color: "000000", opacity: 0.12, blur: 6, offset: 2, angle: 90 });

function base(title, notes) {
  const s = pres.addSlide(); s.background = { color: "FFFFFF" };
  s.addText(title, { x: 0.6, y: 0.35, w: 8.8, h: 0.7, fontFace: F.head, fontSize: 32, bold: true, color: D, margin: 0, isTextBox: true });
  if (notes) s.addNotes(notes);
  return s;
}
function card(s, x, y, w, h, head, body, color = L) {
  s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color }, shadow: shadow() });
  s.addText(head, { x: x + 0.2, y: y + 0.15, w: w - 0.4, h: 0.4, fontFace: F.body, fontSize: 16, bold: true, color: M, margin: 0, isTextBox: true });
  s.addText(body, { x: x + 0.2, y: y + 0.6, w: w - 0.4, h: h - 0.75, fontFace: F.body, fontSize: 14, color: T, margin: 0, valign: "top", isTextBox: true });
}

// 1 Judul
let s = pres.addSlide(); s.background = { color: D };
s.addText("Agen AI untuk Analisis Kerentanan Pangan", { x: 0.6, y: 1.4, w: 8.8, h: 1.4, fontFace: F.head, fontSize: 40, bold: true, color: "FFFFFF", margin: 0, isTextBox: true });
s.addText("Rancangan, implementasi, dan penerapan di cloud", { x: 0.6, y: 2.9, w: 8.8, h: 0.5, fontFace: F.body, fontSize: 20, color: "CFE3D6", margin: 0, isTextBox: true });
s.addText("FR.IA.04A · Skema Pengembang Agen AI (SKK-61-07/2026)", { x: 0.6, y: 4.6, w: 8.8, h: 0.4, fontFace: F.body, fontSize: 14, color: A, margin: 0, isTextBox: true });
s.addNotes("Pembuka (1 menit): tugas asesor, hasil yang dibawa hari ini: agen yang berjalan, dapat dijelaskan, dan terpasang di cloud.");

// 2 Skenario
s = base("Masalah dan tujuan", "Skenario asesor: data perusahaan, buat agen yang menganalisis dan mengusulkan tindak lanjut. Datanya: persentase daerah rentan rawan pangan nasional 2018-2025.");
card(s, 0.6, 1.4, 4.2, 3.5, "Skenario", "Data tahunan 2018–2025: jumlah kabupaten/kota rentan dan tidak rentan, serta persentase rentan nasional.\n\nDiminta: agen yang menganalisis dan mengusulkan tindak lanjut.");
card(s, 5.2, 1.4, 4.2, 3.5, "Tujuan rancangan", "Angka dihitung alat, bukan ditebak model.\nSetiap temuan dapat ditelusuri.\nLaporan memisahkan fakta, hipotesis, dan rekomendasi.\nBerjalan stabil di cloud.");

// 3 Data + chart
s = base("Data: turun lalu melonjak di 2025", "Tunjukkan grafik. 2018: 16,73%. Terendah 2024: 12,06%. 2025 naik jadi 15,76%, +3,7 poin, +19 daerah, lonjakan terbesar.");
const yrs = ["2018","2019","2020","2021","2022","2023","2024","2025"], vals = [16.73,14.40,13.62,14.40,14.40,13.23,12.06,15.76];
s.addChart(pres.charts.LINE, [{ name: "% daerah rentan", labels: yrs, values: vals }], {
  x: 0.6, y: 1.3, w: 5.8, h: 3.8, chartColors: [M], lineSize: 3, lineDataSymbolSize: 8,
  showTitle: true, title: "Persentase daerah rentan rawan pangan (%)", titleFontFace: "Calibri", titleFontSize: 14, titleColor: T,
  showValue: true, dataLabelPosition: "t", dataLabelFontSize: 11, dataLabelColor: T, dataLabelFontFace: "Calibri",
  catAxisLabelColor: G, valAxisLabelColor: G, catAxisLabelFontFace: "Calibri", valAxisLabelFontFace: "Calibri", catAxisLabelFontSize: 11, valAxisLabelFontSize: 11,
  valAxisMinVal: 10, valAxisMaxVal: 18, valGridLine: { color: "E3E8E5", size: 0.5 }, catGridLine: { style: "none" }, showLegend: false });
s.addText("+3,7 pp", { x: 6.8, y: 1.5, w: 2.6, h: 0.9, fontFace: F.head, fontSize: 48, bold: true, color: A, margin: 0, isTextBox: true });
s.addText("lonjakan 2024→2025, terbesar dalam 8 tahun (+19 daerah)", { x: 6.8, y: 2.45, w: 2.6, h: 0.9, fontFace: F.body, fontSize: 14, color: T, margin: 0, isTextBox: true });
s.addText("Titik terendah 12,06% (2024)", { x: 6.8, y: 3.7, w: 2.6, h: 0.6, fontFace: F.body, fontSize: 14, color: G, margin: 0, isTextBox: true });

// 4 Arsitektur
s = base("Arsitektur: alat menghitung, model menjelaskan", "Alur: data -> validasi -> alat analisis -> pengetahuan disuntik -> LLM menyusun narasi -> guardrail -> laporan + jejak. Jika LLM gagal, laporan aturan.");
const steps = [["Data CSV", "dari Google Sheets asesor"], ["Alat Python", "validasi, tren, anomali, proyeksi"], ["Pengetahuan", "konsep & opsi tindak lanjut"], ["LLM", "narasi dari hasil alat"], ["Guardrail", "angka diperiksa, fallback"]];
steps.forEach((st, i) => {
  const x = 0.5 + i * 1.82;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.9, w: 1.62, h: 2.0, rectRadius: 0.08, fill: { color: i === 3 ? M : L }, shadow: shadow() });
  s.addText(st[0], { x: x + 0.1, y: 2.05, w: 1.42, h: 0.5, fontFace: F.body, fontSize: 16, bold: true, color: i === 3 ? "FFFFFF" : D, margin: 0, align: "center", isTextBox: true });
  s.addText(st[1], { x: x + 0.1, y: 2.65, w: 1.42, h: 1.1, fontFace: F.body, fontSize: 14, color: i === 3 ? "FFFFFF" : T, margin: 0, align: "center", valign: "top", isTextBox: true });
  if (i < 4) s.addText("→", { x: x + 1.57, y: 2.6, w: 0.3, h: 0.5, fontSize: 20, color: A, bold: true, margin: 0, align: "center", isTextBox: true });
});
s.addText("Keluaran: laporan 5 bagian + jejak alat + butir pengetahuan yang dipakai", { x: 0.6, y: 4.4, w: 8.8, h: 0.5, fontFace: F.body, fontSize: 16, color: G, margin: 0, isTextBox: true });

// 5 Keandalan & explainability
s = base("Keandalan dan explainability", "Contoh keandalan: validate menghitung ulang persen dari jumlah daerah. Contoh explainability: tiap angka punya jejak alat. Demo: tunjukkan panel 'Jejak alat'.");
card(s, 0.6, 1.4, 4.2, 3.5, "Keandalan", "Validasi data: total 514 wilayah konsisten, persen dihitung ulang.\nAngka hanya dari alat.\nGuardrail menandai angka laporan yang tak dikenal.\nLLM gagal: laporan aturan tetap terbit.\n7 tes otomatis.");
card(s, 5.2, 1.4, 4.2, 3.5, "Explainability", "Jejak alat untuk tiap perhitungan.\nBagian terpisah: fakta, hipotesis, rekomendasi.\nHipotesis diawali \"Mungkin\"; tanpa klaim sebab-akibat.\nKeterbatasan data dinyatakan.");

// 6 Pengetahuan & prompt
s = base("Pengetahuan dan prompt", "Akuisisi: data asesor + konsep domain. Representasi: CSV + butir teks ber-id sumber. Injeksi: retrieve kata kunci. Prompt: peran, aturan angka, format.");
card(s, 0.6, 1.4, 2.8, 3.5, "Akuisisi & representasi", "Data tahunan → CSV.\nKonsep domain → butir teks ber-id berkas#baris.");
card(s, 3.6, 1.4, 2.8, 3.5, "Injeksi", "Butir paling relevan dicari lalu disuntik ke konteks bersama hasil alat.");
card(s, 6.6, 1.4, 2.8, 3.5, "Prompt", "Peran analis; hanya angka hasil alat; sebut tahun dan nilai; format 5 bagian; maks. 350 kata.");

// 7 Cloud
s = base("Penerapan di cloud", "Docker di VM cloud, port hanya localhost, akses lewat Tailscale HTTPS. Key LLM di .env izin 600, bukan di kode.");
const dep = [["Virtualisasi", "Kontainer Docker, batas memori 192 MB, restart otomatis"], ["Keamanan", "Bind 127.0.0.1; key LLM di .env (izin 600), bukan di kode"], ["Akses", "Tailscale HTTPS, hanya anggota tailnet"], ["Operasional", "Endpoint /healthz; deploy dengan docker compose"]];
dep.forEach((d, i) => card(s, 0.6 + (i % 2) * 4.6, 1.4 + Math.floor(i / 2) * 1.8, 4.2, 1.6, d[0], d[1]));

// 8 Hasil
s = base("Hasil analisis dan tindak lanjut", "Demo langsung di sini. Tekankan: ini rekomendasi awal, perlu data per kabupaten/kota.");
card(s, 0.6, 1.4, 4.2, 3.5, "Temuan", "Tren 2018–2025: −0,234 pp/tahun, R² 0,157 (lemah).\nLonjakan 2024→2025 +3,7 pp, z = 1,96.\nProyeksi 2026 indikatif: 13,37% (tren) atau 15,76% (bertahan).");
card(s, 5.2, 1.4, 4.2, 3.5, "Tindak lanjut", "Audit data 2025, petakan daerah yang berpindah ke rentan.\nBandingkan indikator penyusun 2024 vs 2025.\nPrioritaskan daerah rentan berulang.\nAmbang peringatan dini > 2 pp.");

// 9 Keterbatasan
s = pres.addSlide(); s.background = { color: D };
s.addText("Keterbatasan dan langkah berikut", { x: 0.6, y: 0.5, w: 8.8, h: 0.7, fontFace: F.head, fontSize: 32, bold: true, color: "FFFFFF", margin: 0, isTextBox: true });
s.addText([
  { text: "Hanya 8 titik tahunan, tingkat nasional", options: { bullet: true, breakLine: true } },
  { text: "Tanpa data per kabupaten/kota dan variabel penjelas", options: { bullet: true, breakLine: true } },
  { text: "Penyebab lonjakan 2025 masih hipotesis", options: { bullet: true, breakLine: true } },
  { text: "Berikutnya: data per daerah, evaluasi kualitas laporan LLM, pemantauan", options: { bullet: true } },
], { x: 0.6, y: 1.6, w: 8.8, h: 2.6, fontFace: F.body, fontSize: 20, color: "FFFFFF", paraSpaceAfter: 10, margin: 0, valign: "top", isTextBox: true });
s.addText("Terima kasih · Tanya jawab (10 menit)", { x: 0.6, y: 4.5, w: 8.8, h: 0.5, fontFace: F.body, fontSize: 18, color: A, margin: 0, isTextBox: true });
s.addNotes("Tutup dan buka tanya jawab. Siap jawab: kenapa tren linear lemah, bagaimana guardrail bekerja, bagaimana jika LLM gagal.");

pres.writeFile({ fileName: "Presentasi-Agen-AI-Pangan.pptx" }).then(() => console.log("ok"));
