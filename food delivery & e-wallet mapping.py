import csv
import io
from typing import Dict, List, Set

import pandas as pd
import streamlit as st

FOOD_OPTIONS = ["GoFood", "GrabFood", "ShopeeFood"]
WALLET_OPTIONS = ["GoPay", "DANA", "OVO", "ShopeePay"]

# Ringkasan agregat berdasarkan jurnal. Tidak berisi identitas individu.
JOURNAL = {
    "total": 22,
    "food_users": 18,
    "wallet_users": 17,
    "both": 17,
    "food_only": 1,
    "wallet_only": 0,
    "neither": 4,
    "app_counts": {"GoFood": 13, "ShopeeFood": 11, "DANA": 13, "GoPay": 10},
}

# Data sintetis untuk mencoba fitur interaktif; bukan data individu jurnal.
SAMPLE_RECORDS = [
    {"id": "M01", "food": ["GoFood"], "wallet": ["DANA"]},
    {"id": "M02", "food": ["GoFood", "GrabFood"], "wallet": ["GoPay"]},
    {"id": "M03", "food": ["ShopeeFood"], "wallet": ["DANA"]},
    {"id": "M04", "food": ["GoFood"], "wallet": []},
    {"id": "M05", "food": [], "wallet": ["OVO"]},
    {"id": "M06", "food": [], "wallet": []},
]

st.markdown("""
<style>
.stApp {background:#f5f7fb;}
.block-container {max-width:1280px;padding-top:1.35rem;padding-bottom:2.5rem;}
.brand {display:flex;align-items:center;gap:12px;margin-bottom:1rem;}
.brand-icon {width:46px;height:46px;display:flex;align-items:center;justify-content:center;
 background:#2563eb;color:#fff;border-radius:14px;font-size:1.5rem;}
.brand-name {color:#172554;font-size:1.15rem;font-weight:850;letter-spacing:.02em;}
.brand-sub {color:#64748b;font-size:.67rem;letter-spacing:.06em;}
.hero {background:linear-gradient(125deg,#172554,#1e40af 58%,#2563eb);color:white;
 padding:1.7rem 1.8rem;border-radius:20px;margin-bottom:1rem;box-shadow:0 12px 28px #1e40af20;}
.hero-kicker {color:#bfdbfe;font-size:.73rem;letter-spacing:.11em;font-weight:700;}
.hero h1 {color:white;font-size:2.2rem;margin:.3rem 0;line-height:1.15;}
.hero p {color:#dbeafe;margin:.3rem 0 .8rem;}
.chip {display:inline-block;border:1px solid #dbeafe55;background:#ffffff18;color:#eff6ff;
 border-radius:999px;padding:.27rem .65rem;margin-right:.35rem;font-size:.72rem;font-weight:600;}
.section-title {font-size:1.4rem;font-weight:800;color:#0f172a;margin:.2rem 0 .1rem;}
.section-sub {color:#64748b;font-size:.84rem;margin-bottom:1rem;}
.metric {background:white;border:1px solid #e5eaf2;border-radius:16px;padding:1rem;min-height:112px;
 box-shadow:0 3px 12px #0f172a08;}
.metric-label {color:#64748b;font-size:.78rem;font-weight:600;}
.metric-value {font-size:2rem;font-weight:850;color:#0f172a;line-height:1.25;margin:.18rem 0;}
.metric-note {color:#94a3b8;font-size:.72rem;}
.notice {border:1px solid #f5d58a;background:#fffbeb;color:#854d0e;padding:.75rem .9rem;
 border-radius:12px;font-size:.82rem;margin:.5rem 0 1rem;}
.panel-title {font-weight:800;color:#172554;margin:.3rem 0 .65rem;}
.venn {background:white;border:1px solid #e5eaf2;border-radius:16px;padding:.5rem;}
div[data-testid="stRadio"] > div {gap:.35rem;}
div[data-testid="stRadio"] label {background:white;border:1px solid #e2e8f0;padding:.42rem .8rem;border-radius:11px;}
.stButton>button,.stDownloadButton>button {border-radius:11px;font-weight:700;min-height:2.55rem;}
div[data-testid="stForm"] {background:#f8fafc;border:1px solid #e5eaf2;border-radius:15px;padding:1rem;}
</style>
<div class="brand">

</div>
<div class="hero">
  <div class="hero-kicker">SMART DIGITAL USAGE MAPPING</div>
  <h1>Pemetaan Pilihan Aplikasi Pemesan Antar dan Dompet Digital Menggunakan Operasi Himpunan.</h1>
  <span class="chip">Set Theory</span><span class="chip">Data Mapping</span><span class="chip">Interactive Analysis</span>
</div>
""", unsafe_allow_html=True)

if "records" not in st.session_state:
    st.session_state.records = [dict(r) for r in SAMPLE_RECORDS]
if "notice" not in st.session_state:
    st.session_state.notice = "Data awal merupakan data simulasi, bukan data individu dari jurnal."

MENU = ["Dashboard", "Data Responden", "Analisis Himpunan", "Combination Finder", "Laporan"]
page = st.radio("Navigasi PETA-KOMBI", MENU, horizontal=True, label_visibility="collapsed")


def stats(records: List[Dict]) -> Dict:
    universe: Set[str] = {r["id"] for r in records}
    a = {r["id"] for r in records if r["food"]}
    b = {r["id"] for r in records if r["wallet"]}
    return {
        "total": len(universe), "a": len(a), "b": len(b), "union": len(a | b),
        "both": len(a & b), "a_only": len(a - b), "b_only": len(b - a),
        "neither": len(universe - (a | b)),
    }


def pct(n: int, total: int) -> str:
    return f"{100*n/total:.2f}%" if total else "0.00%"


def metric(col, label, value, note):
    with col:
        st.markdown(
            f'<div class="metric"><div class="metric-label">{label}</div>'
            f'<div class="metric-value">{value}</div><div class="metric-note">{note}</div></div>',
            unsafe_allow_html=True,
        )


def venn_svg(a_only: int, both: int, b_only: int, neither: int) -> str:
    return f"""
    <div class="venn"><svg viewBox="0 0 720 330" width="100%" role="img" aria-label="Diagram Venn">
      <text x="248" y="42" text-anchor="middle" font-size="19" font-weight="700" fill="#1d4ed8">A</text>
      <text x="472" y="42" text-anchor="middle" font-size="19" font-weight="700" fill="#0f766e">B</text>
      <circle cx="290" cy="157" r="112" fill="#60a5fa" fill-opacity=".34" stroke="#2563eb" stroke-width="3"/>
      <circle cx="430" cy="157" r="112" fill="#5eead4" fill-opacity=".34" stroke="#0f766e" stroke-width="3"/>
      <text x="245" y="157" text-anchor="middle" font-size="28" font-weight="800" fill="#1e3a8a">{a_only}</text>
      <text x="360" y="157" text-anchor="middle" font-size="28" font-weight="800" fill="#0f172a">{both}</text>
      <text x="475" y="157" text-anchor="middle" font-size="28" font-weight="800" fill="#115e59">{b_only}</text>
      <text x="245" y="184" text-anchor="middle" font-size="12" fill="#1e40af">A saja</text>
      <text x="360" y="184" text-anchor="middle" font-size="12" fill="#334155">Irisan</text>
      <text x="475" y="184" text-anchor="middle" font-size="12" fill="#0f766e">B saja</text>
      <rect x="545" y="76" width="145" height="155" rx="14" fill="#f8fafc" stroke="#cbd5e1"/>
      <text x="617" y="111" text-anchor="middle" font-size="12" fill="#64748b">Di luar A dan B</text>
      <text x="617" y="157" text-anchor="middle" font-size="30" font-weight="800" fill="#334155">{neither}</text>
      <text x="617" y="182" text-anchor="middle" font-size="12" fill="#64748b">Tidak keduanya</text>
      <text x="360" y="305" text-anchor="middle" font-size="12" fill="#64748b">Angka menunjukkan jumlah responden di setiap daerah.</text>
    </svg></div>"""


def csv_records(records: List[Dict]) -> str:
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["Kode Responden", "Aplikasi Pesan Antar", "Dompet Digital"])
    for r in records:
        writer.writerow([r["id"], ", ".join(r["food"]), ", ".join(r["wallet"])])
    return out.getvalue()


def journal_text() -> str:
    d = JOURNAL
    union = d["food_users"] + d["wallet_users"] - d["both"]
    return (
        "PETA-KOMBI — RINGKASAN DATA JURNAL ASLI\n\n"
        f"Total responden: {d['total']}\nPengguna pesan antar: {d['food_users']} ({pct(d['food_users'], d['total'])})\n"
        f"Pengguna dompet digital: {d['wallet_users']} ({pct(d['wallet_users'], d['total'])})\n"
        f"Gabungan A ∪ B: {union} ({pct(union, d['total'])})\nIrisan A ∩ B: {d['both']} ({pct(d['both'], d['total'])})\n"
        f"A − B: {d['food_only']} ({pct(d['food_only'], d['total'])})\nB − A: {d['wallet_only']} ({pct(d['wallet_only'], d['total'])})\n"
        f"Komplemen A ∪ B: {d['neither']} ({pct(d['neither'], d['total'])})\n\n"
        "Rincian aplikasi yang tercantum: GoFood 13, ShopeeFood 11, DANA 13, GoPay 10.\n"
        "Catatan: ini adalah data agregat jurnal, bukan data pilihan setiap responden.\n"
    )


def sim_text(records: List[Dict]) -> str:
    s = stats(records)
    return (
        "PETA-KOMBI — LAPORAN DATA SIMULASI\n\n"
        f"Total responden: {s['total']}\nPengguna pesan antar: {s['a']}\nPengguna dompet digital: {s['b']}\n"
        f"Gabungan A ∪ B: {s['union']}\nIrisan A ∩ B: {s['both']}\nA − B: {s['a_only']}\n"
        f"B − A: {s['b_only']}\nTidak keduanya: {s['neither']}\n\n"
        "Catatan: data simulasi, bukan data individu penelitian.\n"
    )


if page == "Dashboard":
    st.markdown('<div class="section-title">Dashboard Overview</div>', unsafe_allow_html=True)
    st.markdown('<div class="notice"><b>DATA JURNAL ASLI</b> · 22 Responden. Data simulasi untuk mencoba fitur tersedia di menu Data Responden.</div>', unsafe_allow_html=True)
    d = JOURNAL
    cols = st.columns(4)
    metric(cols[0], "Total responden", d["total"], "Seluruh responden")
    metric(cols[1], "Pengguna pesan antar", d["food_users"], pct(d["food_users"], d["total"]))
    metric(cols[2], "Pengguna dompet digital", d["wallet_users"], pct(d["wallet_users"], d["total"]))
    metric(cols[3], "Menggunakan keduanya", d["both"], pct(d["both"], d["total"]))
    st.write("")
    left, right = st.columns([1.1, 1])
    with left:
        st.markdown('<div class="panel-title">Hasil Operasi Himpunan — Data Jurnal</div>', unsafe_allow_html=True)
        st.dataframe(pd.DataFrame([
            ["A ∪ B", "Gabungan", 18, "81,82%"], ["A ∩ B", "Irisan", 17, "77,27%"],
            ["A − B", "Pesan antar saja", 1, "4,55%"], ["B − A", "Dompet digital saja", 0, "0,00%"],
            ["(A ∪ B)ᶜ", "Tidak menggunakan keduanya", 4, "18,18%"],
        ], columns=["Operasi", "Keterangan", "Jumlah", "Persentase"]), use_container_width=True, hide_index=True)
    with right:
        st.markdown('<div class="panel-title">Aplikasi Paling Banyak Digunakan</div>', unsafe_allow_html=True)
        app_df = pd.DataFrame({"Aplikasi": list(d["app_counts"]), "Jumlah pengguna": list(d["app_counts"].values())}).set_index("Aplikasi")
        st.bar_chart(app_df, height=265, use_container_width=True)

elif page == "Data Responden":
    st.markdown('<div class="section-title">Data Responden</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Tambahkan atau hapus responden untuk mencoba sistem pemetaan.</div>', unsafe_allow_html=True)
    st.markdown('<div class="notice"><b>DATA SIMULASI</b> · Data contoh di bawah dibuat untuk menguji prototype, bukan rekaman individu dari 22 responden jurnal.</div>', unsafe_allow_html=True)
    with st.form("add_record", clear_on_submit=True):
        st.markdown("**Tambah responden baru**")
        c1, c2, c3 = st.columns([.8, 1.2, 1.2])
        with c1:
            respondent_id = st.text_input("Kode responden", placeholder="Contoh: M07")
        with c2:
            food = st.multiselect("Aplikasi pesan antar", FOOD_OPTIONS, placeholder="Pilih aplikasi")
        with c3:
            wallet = st.multiselect("Dompet digital", WALLET_OPTIONS, placeholder="Pilih dompet digital")
        submit = st.form_submit_button("＋ Tambahkan Responden", use_container_width=True, type="primary")
    if submit:
        clean_id = respondent_id.strip().upper()
        existing = {r["id"] for r in st.session_state.records}
        if not clean_id:
            st.error("Masukkan kode responden terlebih dahulu.")
        elif clean_id in existing:
            st.error("Kode responden sudah digunakan.")
        else:
            st.session_state.records.append({"id": clean_id, "food": list(food), "wallet": list(wallet)})
            st.session_state.notice = "Responden berhasil ditambahkan ke data simulasi."
            st.success(st.session_state.notice)
            st.rerun()
    st.caption(st.session_state.notice)
    records = st.session_state.records
    st.markdown(f"**Daftar Responden Simulasi** · {len(records)} data")
    if records:
        table = [{"Kode responden": r["id"], "Aplikasi pesan antar": ", ".join(r["food"]) or "Tidak ada", "Dompet digital": ", ".join(r["wallet"]) or "Tidak ada"} for r in records]
        st.dataframe(pd.DataFrame(table), use_container_width=True, hide_index=True)
        dc, rc = st.columns([1.5, 1])
        with dc:
            delete_id = st.selectbox("Pilih kode untuk dihapus", [r["id"] for r in records])
            if st.button("🗑️ Hapus Responden Terpilih", use_container_width=True):
                st.session_state.records = [r for r in records if r["id"] != delete_id]
                st.session_state.notice = f"Responden {delete_id} berhasil dihapus dari data simulasi."
                st.rerun()
        with rc:
            st.write("")
            st.write("")
            if st.button("↻ Reset Data Simulasi", use_container_width=True):
                st.session_state.records = [dict(r) for r in SAMPLE_RECORDS]
                st.session_state.notice = "Data simulasi dikembalikan ke data contoh awal."
                st.rerun()
        st.download_button("⬇️ Unduh Data Simulasi (CSV)", csv_records(records), "food_delivery_e_wallet_data_simulasi.csv", "text/csv", use_container_width=True)
    else:
        st.info("Belum ada responden. Tambahkan data melalui formulir di atas.")

elif page == "Analisis Himpunan":
    st.markdown('<div class="section-title">Set Operation Mapping</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Perhitungan otomatis untuk gabungan, irisan, selisih, dan komplemen.</div>', unsafe_allow_html=True)
    source = st.radio("Pilih sumber data", ["Data jurnal asli", "Data simulasi"], horizontal=True)
    if source == "Data jurnal asli":
        d = JOURNAL
        total, a, b, both = d["total"], d["food_users"], d["wallet_users"], d["both"]
        a_only, b_only, neither = d["food_only"], d["wallet_only"], d["neither"]
        union = a + b - both
        st.caption("Angka agregat berasal dari hasil penelitian dalam jurnal.")
    else:
        s = stats(st.session_state.records)
        total, a, b, both = s["total"], s["a"], s["b"], s["both"]
        a_only, b_only, neither, union = s["a_only"], s["b_only"], s["neither"], s["union"]
        st.caption("Angka dihitung dari data simulasi yang dapat diedit di menu Data Responden.")
    cols = st.columns(4)
    metric(cols[0], "Himpunan semesta (U)", total, "Total responden")
    metric(cols[1], "Gabungan (A ∪ B)", union, "Minimal satu layanan")
    metric(cols[2], "Irisan (A ∩ B)", both, "Menggunakan keduanya")
    metric(cols[3], "Komplemen (A ∪ B)ᶜ", neither, "Tidak menggunakan keduanya")
    st.write("")
    st.markdown('<div class="panel-title">Visualisasi Empat Daerah Himpunan</div>', unsafe_allow_html=True)
    st.markdown(venn_svg(a_only, both, b_only, neither), unsafe_allow_html=True)
    left, right = st.columns([1.1, 1])
    with left:
        st.markdown('<div class="panel-title">Hasil Set Operation</div>', unsafe_allow_html=True)
        rows = [["A", "Pengguna pesan antar", a, pct(a, total)], ["B", "Pengguna dompet digital", b, pct(b, total)],
                ["A ∪ B", "Gabungan", union, pct(union, total)], ["A ∩ B", "Irisan", both, pct(both, total)],
                ["A − B", "Pesan antar saja", a_only, pct(a_only, total)], ["B − A", "Dompet digital saja", b_only, pct(b_only, total)],
                ["(A ∪ B)ᶜ", "Tidak keduanya", neither, pct(neither, total)]]
        st.dataframe(pd.DataFrame(rows, columns=["Operasi", "Keterangan", "Jumlah", "Persentase"]), use_container_width=True, hide_index=True)
    with right:
        st.markdown('<div class="panel-title">Distribusi Empat Daerah</div>', unsafe_allow_html=True)
        st.bar_chart(pd.DataFrame({"Jumlah": [a_only, both, b_only, neither]}, index=["A saja", "A dan B", "B saja", "Di luar A dan B"]), height=245, use_container_width=True)
        st.markdown('<div class="panel-title">Validasi Inklusi–Eksklusi</div>', unsafe_allow_html=True)
        st.latex(r"n(A\cup B)=n(A)+n(B)-n(A\cap B)")
        st.code(f"{union} = {a} + {b} - {both}")
        if union == a + b - both and a_only + both + b_only + neither == total:
            st.success("Validasi berhasil: hasil gabungan dan empat daerah sesuai.")
        else:
            st.error("Validasi tidak sesuai. Periksa kembali data.")

elif page == "Combination Finder":
    st.markdown('<div class="section-title">Combination Finder</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Cari responden berdasarkan kombinasi pilihan aplikasi pesan antar dan dompet digital.</div>', unsafe_allow_html=True)
    st.markdown('<div class="notice"><b>DATA SIMULASI</b> · Pencarian ini membutuhkan data responden per individu. Jurnal menyajikan hasil agregat, bukan rincian pilihan setiap responden.</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        food_filter = st.selectbox("Aplikasi pesan antar", ["Semua aplikasi"] + FOOD_OPTIONS)
    with c2:
        wallet_filter = st.selectbox("Dompet digital", ["Semua dompet digital"] + WALLET_OPTIONS)
    matches = [r for r in st.session_state.records if (food_filter == "Semua aplikasi" or food_filter in r["food"]) and (wallet_filter == "Semua dompet digital" or wallet_filter in r["wallet"])]
    metric(st.columns(1)[0], "Hasil pencocokan", len(matches), "Responden cocok dengan filter yang dipilih")
    if matches:
        rows = [{"Kode responden": r["id"], "Aplikasi pesan antar": ", ".join(r["food"]) or "Tidak ada", "Dompet digital": ", ".join(r["wallet"]) or "Tidak ada", "Status": "Cocok"} for r in matches]
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    else:
        st.info("Belum ada responden yang cocok. Coba kombinasi lain atau tambahkan data.")
    st.caption("Pencocokan menunjukkan kedua jenis aplikasi digunakan oleh responden yang sama, bukan konfirmasi bahwa dompet digital diterima untuk membayar pesanan pada aplikasi pesan antar.")

elif page == "Laporan":
    st.markdown('<div class="section-title">Report Center</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Tinjau dan unduh ringkasan hasil pemetaan.</div>', unsafe_allow_html=True)
    source = st.radio("Sumber laporan", ["Data jurnal asli", "Data simulasi"], horizontal=True, key="report_source")
    if source == "Data jurnal asli":
        report = journal_text()
        d = JOURNAL
        rows = [["Total responden", d["total"], pct(d["total"], d["total"])], ["Pengguna pesan antar", d["food_users"], pct(d["food_users"], d["total"])],
                ["Pengguna dompet digital", d["wallet_users"], pct(d["wallet_users"], d["total"])], ["Gabungan A ∪ B", d["food_users"] + d["wallet_users"] - d["both"], pct(d["food_users"] + d["wallet_users"] - d["both"], d["total"])],
                ["Irisan A ∩ B", d["both"], pct(d["both"], d["total"])], ["A − B", d["food_only"], pct(d["food_only"], d["total"])],
                ["B − A", d["wallet_only"], pct(d["wallet_only"], d["total"])], ["Tidak keduanya", d["neither"], pct(d["neither"], d["total"])]]
        filename = "food_delivery_e_wallet_ringkasan_jurnal"
    else:
        report = sim_text(st.session_state.records)
        s = stats(st.session_state.records)
        rows = [["Total responden", s["total"], pct(s["total"], s["total"])], ["Pengguna pesan antar", s["a"], pct(s["a"], s["total"])],
                ["Pengguna dompet digital", s["b"], pct(s["b"], s["total"])], ["Gabungan A ∪ B", s["union"], pct(s["union"], s["total"])],
                ["Irisan A ∩ B", s["both"], pct(s["both"], s["total"])], ["A − B", s["a_only"], pct(s["a_only"], s["total"])],
                ["B − A", s["b_only"], pct(s["b_only"], s["total"])], ["Tidak keduanya", s["neither"], pct(s["neither"], s["total"])]]
        filename = "food_delivery_e_wallet_laporan_simulasi"
    st.markdown('<div class="panel-title">PETA-KOMBI ANALYSIS REPORT</div>', unsafe_allow_html=True)
    st.dataframe(pd.DataFrame(rows, columns=["Metrik", "Jumlah", "Persentase"]), use_container_width=True, hide_index=True)
    csv_out = io.StringIO()
    writer = csv.writer(csv_out)
    writer.writerow(["Metrik", "Jumlah", "Persentase"])
    writer.writerows(rows)
    c1, c2 = st.columns(2)
    with c1:
        st.download_button("⬇️ Unduh Laporan (.txt)", report, f"{filename}.txt", "text/plain", use_container_width=True)
    with c2:
        st.download_button("⬇️ Unduh Ringkasan (.csv)", csv_out.getvalue(), f"{filename}.csv", "text/csv", use_container_width=True)
    if source == "Data jurnal asli":
        st.caption("Laporan ini merangkum angka agregat jurnal; rincian identitas dan pilihan setiap responden tidak tersedia.")
    else:
        st.caption("Laporan ini berasal dari data simulasi dan tidak boleh dilaporkan sebagai hasil penelitian asli.")

st.markdown("""
<hr style="border:none;border-top:1px solid #e2e8f0;margin-top:2rem;">
<div style="display:flex;justify-content:space-between;gap:1rem;flex-wrap:wrap;color:#94a3b8;font-size:.72rem;">
""", unsafe_allow_html=True)
