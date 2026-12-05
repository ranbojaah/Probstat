"""Halaman Permintaan & Peramalan: eksplorasi permintaan harian, uji hari/bulan, perbandingan metode forecast, dan faktor event."""
from __future__ import annotations

from datetime import date, timedelta

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import config as cfg
from core import cache
from core import forecast as fc_mod
from core import permintaan as perm_mod
from core import stats as stats_mod
from database import db
from ui import components as ui


@st.cache_data(show_spinner=False)
def _evaluasi(df, kol):
    return fc_mod.evaluasi_rolling_origin(df, kol, n_uji=42)


def render() -> None:
    ui.page_header("Prediksi Kebutuhan Bahan", "Ketahui berapa banyak bahan yang perlu disiapkan berdasarkan riwayat kebutuhan.")
    # ui.link_halaman("dataset", "Kelola Data", ":material/database:")
    df_kg = cache.get_permintaan_kg()
    items = [c[:-6] for c in df_kg.columns if c.endswith("_porsi") and c[:-6]+"_kg" in df_kg.columns]
    if df_kg.empty or not items:
        ui.empty_state("Belum ada riwayat kebutuhan", "Tambahkan data harian melalui Kelola Data.")
        return
    a,b,c = st.columns([2,1,1])
    item = a.selectbox("Bahan baku", items, format_func=lambda k: cfg.ITEM_LABEL.get(k,k.title()))
    satuan = b.radio("Satuan", ["kg", "porsi"], horizontal=True)
    horizon = c.selectbox("Periode prediksi", [3,7,14], index=1, format_func=lambda n: f"{n} hari")
    kol = f"{item}_{satuan}"
    valid = df_kg.dropna(subset=[kol, "tanggal"])
    if len(valid) < 28:
        st.warning("Diperlukan minimal 28 catatan harian untuk membandingkan metode prediksi.")
        return
    akhir = pd.to_datetime(valid["tanggal"]).max().date()
    awal = max(date.today(), akhir + timedelta(days=1))
    st.caption(f" Kg dihitung dari asumsi berat per porsi." if satuan == "kg" else "")
    if (awal-akhir).days > 30:
        st.warning("Riwayat sudah lebih dari 30 hari. Hasil merupakan proyeksi pola lama, bukan kondisi terkini.")
    tab = st.radio("Tampilan", ["Prediksi kebutuhan", "Riwayat & pola"], horizontal=True, label_visibility="collapsed")
    if tab == "Riwayat & pola":
        _riwayat(valid, kol, item, satuan)
        return
    with st.spinner("Menghitung perkiraan kebutuhan..."):
        tbl, terbaik, _ = _evaluasi(valid, kol)
    with st.expander("Pengaturan prediksi (opsional)"):
        mulai = st.date_input("Tanggal mulai", value=awal, min_value=akhir+timedelta(days=1))
        metode = st.selectbox("Metode", ["Otomatis"]+fc_mod.DAFTAR_METODE)
    metode = terbaik if metode == "Otomatis" else metode
    ev = db.daftar_faktor_event()
    with st.expander("Ada acara atau hari spesial?"):
        st.caption("Penyesuaian manual berlaku untuk semua bahan. Acara yang bertumpuk dikalikan. Ini asumsi, bukan hasil pembelajaran data lokal.")
        with st.form("event_baru"):
            t1,t2 = st.columns(2)
            m = t1.date_input("Mulai acara", value=mulai)
            s = t2.date_input("Selesai acara", value=mulai+timedelta(days=horizon-1))
            pct = st.slider("Perubahan kebutuhan (%)", -90,400,25,5)
            ket = st.text_input("Nama acara")
            if st.form_submit_button("Simpan penyesuaian"):
                if s < m or not ket.strip() or pct == 0:
                    st.error("Periksa tanggal, nama acara, dan perubahan kebutuhan (bukan 0%).")
                else:
                    db.tambah_faktor_event(m,s,1+pct/100,ket.strip())
                    st.rerun()
        if not ev.empty:
            show = ev.copy()
            show["Perubahan (%)"] = ((show.pop("faktor")-1)*100).round(1)
            ui.tampil_df(show, hide_index=True)
            eid = st.selectbox("Pilih acara untuk dihapus", ev["id"].tolist(), format_func=lambda i: str(ev.loc[ev.id==i,"keterangan"].iloc[0])+f" (#{i})")
            if st.button("Hapus acara terpilih"):
                db.hapus_faktor_event(int(eid)); st.rerun()
    r = tbl.loc[tbl.Metode==metode].iloc[0]
    fc = fc_mod.ramal_horizon(valid,kol,metode=metode,horizon=horizon,faktor_event_df=ev,mulai_tanggal=mulai,residual_kuantil=(r.q05_res,r.q95_res))
    peak = fc.loc[fc.forecast_akhir.idxmax()]
    ui.kpi_grid([dict(label="Total kebutuhan",value=f"{ui.angka(fc.forecast_akhir.sum(),1)} {satuan}",hint=f"Selama {horizon} hari",tone="info"),dict(label="Rata-rata per hari",value=f"{ui.angka(fc.forecast_akhir.mean(),1)} {satuan}",hint="Perkiraan harian",tone="info"),dict(label="Kebutuhan tertinggi",value=f"{ui.angka(peak.forecast_akhir,1)} {satuan}",hint=f"{peak.Hari}, {peak.tanggal:%d/%m}",tone="segera")])
    st.info(f"Siapkan persediaan terutama pada {peak.Hari}, {peak.tanggal:%d/%m/%Y}. Total kebutuhan bukan jumlah yang harus dibeli; periksa stok dan masa simpan di Pengadaan.")
    if fc.dipengaruhi_event.any():
        st.warning("Sebagian prediksi sudah disesuaikan dengan asumsi acara.")
    fig = go.Figure(go.Bar(x=fc.tanggal,y=fc.forecast_akhir,marker_color="#2563EB",name="Perkiraan kebutuhan"))
    fig.update_layout(xaxis_title="Tanggal",yaxis_title=f"Kebutuhan ({satuan})")
    ui.tampil_grafik(fig,"prediksi_ringkas")
    tampil = pd.DataFrame({"Tanggal":fc.tanggal.dt.strftime("%d/%m/%Y"),"Hari":fc.Hari,f"Perkiraan ({satuan})":fc.forecast_akhir.round(2),"Rentang perkiraan 90%": [f"{a:.2f} – {b:.2f}" for a,b in zip(fc.batas_bawah,fc.batas_atas)]})
    ui.tampil_df(tampil,hide_index=True)
    st.caption("Rentang menggunakan kuantil kesalahan historis; bukan jaminan cakupan 90% pada masa depan.")

def _riwayat(df_kg, kol, item, satuan):
    g = df_kg.groupby("hari")[kol].mean().dropna()
    if not g.empty:
        st.info(f"Berdasarkan riwayat, kebutuhan rata-rata tertinggi terjadi pada {cfg.HARI_ID[int(g.idxmax())]} ({ui.angka(g.max(),1)} {satuan}).")
        fig = go.Figure(go.Bar(x=[cfg.HARI_ID[int(i)] for i in g.index],y=g.values,marker_color="#2563EB"))
        fig.update_layout(xaxis_title="Hari",yaxis_title=f"Rata-rata ({satuan})")
        ui.tampil_grafik(fig,"pola_ringkas")
    with st.expander("Detail statistik dan kualitas data"):
        lap = perm_mod.laporan_kualitas(df_kg, satuan=satuan)
        ui.kpi_grid([
            dict(label="Jumlah hari pengamatan", value=f"{lap['jumlah_hari']} hari",
                 hint=f"{lap['tanggal_awal']} s.d. {lap['tanggal_akhir']}", tone="info"),
            dict(label="Celah tanggal", value=f"{lap['jumlah_celah']} celah ({lap['hari_tidak_tercatat']} hari)",
                 hint="Tidak diimputasi / tidak dikarang", tone="segera"),
            dict(label="Data tidak tercatat", value=lap["nilai_kosong"], hint="Jumlah nilai yang kosong pada data", tone="aman"),
            dict(label=f"Rata-rata {cfg.ITEM_LABEL.get(item, item)}", value=f"{ui.angka(df_kg[kol].mean(), 2)} {satuan}/hari",
                 hint=f"SD = {ui.angka(df_kg[kol].std(ddof=1), 2)} {satuan}", tone="info"),
        ])
        ui.tampil_df(lap["ringkasan_item"], hide_index=True,
                     column_config={c: st.column_config.NumberColumn(format="%.2f")
                                    for c in ["Rata-rata", "Simpangan baku", "CV", "Median", "Q1", "Q3", "IQR", "Min", "Maks"]})
        if not lap["daftar_celah"].empty:
            st.caption("Tanggal tidak tercatat (penyebab belum diketahui).")
            ui.tampil_df(lap["daftar_celah"], hide_index=True)

        norm = stats_mod.uji_normalitas(df_kg[kol])
        if norm:
            st.markdown(f"**Uji Normalitas Shapiro-Wilk ({cfg.ITEM_LABEL.get(item, item)})**: "
                        f"$W = {ui.angka(norm['W'], 4)}$, $p = {norm['p']:.2e}$, skewness = ${ui.angka(norm['skew'], 2)}$.")
            st.caption("Data tidak normal pada taraf 5%." if norm["p"] < .05 else "Tidak cukup bukti untuk menolak normalitas pada taraf 5%.")

        fig_ts = px.line(df_kg, x="tanggal", y=kol, color_discrete_sequence=["#2563EB"])
        fig_ts.update_layout(xaxis_title="Tanggal", yaxis_title=f"Permintaan ({satuan}/hari)")
        ui.tampil_grafik(fig_ts, "perm_ts")

    with st.expander("Detail statistik pola mingguan"):
        st.markdown("##### Rata-rata Permintaan per Hari dalam Seminggu (dengan rentang perkiraan 95%)")
        g_hari = df_kg.groupby("hari")[kol].agg(["count", "mean", "std", "median"]).reindex(range(7)).reset_index()
        g_hari["Hari"] = g_hari["hari"].map(lambda i: cfg.HARI_ID[int(i)])
        g_hari["CV"] = np.where(g_hari["mean"] > 0, g_hari["std"] / g_hari["mean"], 0.0)
        g_hari["se"] = g_hari["std"] / np.sqrt(g_hari["count"].clip(lower=1))
        g_hari["ci95"] = 1.96 * g_hari["se"]

        fig_h = go.Figure(go.Bar(
            x=g_hari["Hari"], y=g_hari["mean"], marker_color="#2563EB",
            error_y=dict(type="data", array=g_hari["ci95"], visible=True),
            hovertemplate="<b>%{x}</b><br>Rata-rata: %{y:.2f} " + satuan + "<extra></extra>",
        ))
        fig_h.update_layout(xaxis_title="Hari dalam minggu", yaxis_title=f"Rata-rata ({satuan}/hari)")
        ui.tampil_grafik(fig_h, "perm_hari_bar")

        tbl_h = g_hari[["Hari", "count", "mean", "std", "CV", "median"]].rename(
            columns={"count": "n", "mean": f"Rata-rata ({satuan})", "std": f"Simpangan Baku ({satuan})", "median": f"Median ({satuan})"}
        )
        ui.tampil_df(tbl_h, hide_index=True,
                     column_config={c: st.column_config.NumberColumn(format="%.2f") for c in tbl_h.columns if c not in ("Hari", "n")})

        kw_h = stats_mod.kruskal(df_kg.assign(hari_val=df_kg[kol]).rename(columns={"hari": "grup_hari", "hari_val": "hari"}), "grup_hari")
        if kw_h:
            st.write(f"Kruskal-Wallis: H = {kw_h['H']:.2f}, p = {kw_h['p']:.4g}, ukuran efek = {kw_h['eps2']:.3f}.")

    with st.expander("Detail statistik pola bulanan"):
        st.markdown("##### Indeks Musiman Bulanan (Setelah Koreksi Hari-dalam-Minggu)")
        tbl_bln, kw_bln = perm_mod.indeks_musiman_bulanan(df_kg, kol)
        fig_b = go.Figure()
        fig_b.add_bar(x=tbl_bln["Bulan"], y=tbl_bln["Indeks Musiman"], marker_color="#0891B2", name="Indeks Musiman")
        fig_b.add_hline(y=1.0, line_dash="dash", line_color="#6B7280", annotation_text="Rata-rata (1,00)")
        fig_b.update_layout(xaxis_title="Bulan", yaxis_title="Indeks Musiman (rasio)", yaxis_range=[0, max(1.3, float(tbl_bln["Indeks Musiman"].max()) * 1.15)])
        ui.tampil_grafik(fig_b, "perm_bln_bar")

        ui.tampil_df(tbl_bln[["Bulan", "n_hari", "Rata-rata", "Indeks Musiman"]], hide_index=True,
                     column_config={"Rata-rata": st.column_config.NumberColumn(format="%.2f"),
                                    "Indeks Musiman": st.column_config.NumberColumn(format="%.2f")})
        if kw_bln:
            st.markdown(f"**Uji Kruskal-Wallis Efek Bulan (pada rasio terkoreksi hari)**: "
                        f"$H = {ui.angka(kw_bln['H'], 2)}$, $p = {kw_bln['p']:.4g}$, $\\varepsilon^2 = {ui.angka(kw_bln['eps2'], 3)}$.")
        st.caption("Pola bulanan bersifat indikatif, terutama jika riwayat hanya mencakup sedikit tahun.")
        st.caption("Rumus indeks musiman dan Kruskal-Wallis")
        st.latex(r"r_t = \frac{d_t}{\bar{d}_{h(t)}}, \qquad I_m = \frac{\text{rata-rata } r_t \text{ pada bulan } m}{\text{rata-rata keseluruhan } r_t}")
        st.latex(r"H = \frac{12}{N(N+1)}\sum_{j=1}^{k}\frac{R_j^2}{n_j} - 3(N+1)")