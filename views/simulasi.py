
"""Halaman Simulasi & Evaluasi: Backtest & Monte Carlo
(Kebijakan A vs B vs C) dan analisis trade-off layanan vs barang terbuang.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import config as cfg
from core import cache
from core import procurement as proc
from core import shelf_life as sl
from core import simulasi as sim_mod
from database import db
from ui import components as ui


def render() -> None:
    ui.page_header(
        "Simulasi & Evaluasi Kebijakan",
        "Bandingkan cara mengatur stok berdasarkan risiko kehabisan bahan, "
        "jumlah bahan terbuang, dan perkiraan biaya.",
    )

    ui.link_halaman(
        "statistik",
        "Statistik Masa Simpan",
        ":material/monitoring:",
    )

    # =========================================================
    # 1. PERSIAPAN DATA
    # =========================================================

    produk, _, tabel_ref = cache.get_reference()
    df_kg = cache.get_permintaan_kg()
    peta_pid = db.peta_item_ke_produk_id()

    opsi_item = [
        "ayam",
        "daging",
        "lamm",
        "steak",
        "koefte",
        "manual_custom",
    ]

    label_map = {
        **cfg.ITEM_LABEL,
        "manual_custom": "Bahan Lain (Simulasi Manual)",
    }

    c1, c2 = st.columns(2)

    item = c1.selectbox(
        "Bahan yang disimulasikan",
        opsi_item,
        format_func=lambda k: label_map.get(k, k.title()),
    )

    mode_manual = (
        item == "manual_custom"
        or df_kg.empty
        or f"{item}_kg" not in df_kg.columns
    )

    mode_sim = c2.selectbox(
        "Metode evaluasi",
        ["backtest", "montecarlo"] if not mode_manual else ["montecarlo"],
        format_func=lambda m: (
            "Backtest · Menggunakan riwayat permintaan"
            if m == "backtest"
            else "Monte Carlo · Menguji variasi permintaan"
        ),
    )

    # =========================================================
    # 2. PENGATURAN SIMULASI
    # =========================================================

    pid_sim = peta_pid.get(item, 118)

    ms_info = sl.masa_simpan_produk(
        tabel_ref,
        pid_sim,
        "Kulkas",
    )

    ms_def = (
        float(ms_info["min_hari"])
        if pd.notna(ms_info["min_hari"])
        and ms_info["min_hari"] > 0
        else 2.0
    )

    with st.expander(
        "Sesuaikan masa simpan, waktu tunggu, dan biaya"
    ):
        c3, c4, c5 = st.columns(3)

        layanan_pct = c3.slider(
            "Target hari dengan stok mencukupi (%)",
            min_value=85,
            max_value=99,
            value=95,
            step=1,
        )

        L_rata = c4.slider(
            "Waktu tunggu rata-rata (hari)",
            min_value=1.0,
            max_value=5.0,
            value=1.0,
            step=0.5,
        )

        masa_simpan = c5.number_input(
            "Masa simpan bahan (hari)",
            min_value=1.0,
            max_value=30.0,
            value=ms_def,
            step=0.5,
        )

        c6, c7, c8 = st.columns(3)

        L_std = c6.number_input(
            "Variasi waktu tunggu (hari)",
            min_value=0.0,
            max_value=2.0,
            value=0.0,
            step=0.1,
        )

        cu_val = c7.number_input(
            "Biaya kehabisan stok (Rp/kg)",
            min_value=1000.0,
            value=60000.0,
            step=5000.0,
        )

        co_val = c8.number_input(
            "Biaya bahan terbuang (Rp/kg)",
            min_value=1000.0,
            value=40000.0,
            step=5000.0,
        )

    tingkat_layanan = layanan_pct / 100.0

    # =========================================================
    # 3. PARAMETER PERMINTAAN
    # =========================================================

    if mode_manual:
        mm1, mm2 = st.columns(2)

        mean_m = mm1.number_input(
            "Rata-rata permintaan manual (kg/hari)",
            min_value=0.5,
            value=5.0,
            step=0.5,
        )

        cv_m = mm2.slider(
            "Koefisien variasi manual (CV)",
            min_value=0.10,
            max_value=0.60,
            value=0.30,
            step=0.01,
        )

        param_hari = proc.parameter_manual(
            mean_m,
            cv=cv_m,
        )

        kol_kg = None

    else:
        kol_kg = f"{item}_kg"

        param_hari = proc.parameter_per_hari(
            df_kg,
            kol_kg,
        )

    sumber_lbl = "asumsi" if mode_manual else "data"

    st.markdown(
        ui.lencana_sumber(sumber_lbl),
        unsafe_allow_html=True,
    )

    # =========================================================
    # 4. PROSES SIMULASI
    # =========================================================

    hasil = sim_mod.bandingkan_kebijakan(
        param_hari,
        df_kg=df_kg if not mode_manual else None,
        kolom=kol_kg,
        mode=mode_sim,
        n_hari_simulasi=1000,
        masa_simpan_hari=masa_simpan,
        L_rata=L_rata,
        L_std=L_std,
        tingkat_layanan=tingkat_layanan,
        Cu=cu_val,
        Co=co_val,
        seed=42,
    )

    # =========================================================
    # 5. KESIMPULAN SIMULASI
    # =========================================================

    terbaik = hasil.sort_values(
        "Total Biaya Risiko (Rp)"
    ).iloc[0]

    st.markdown("### Hasil Simulasi")

    ui.callout(
        f"<b>Kebijakan paling ekonomis:</b> {terbaik['Kebijakan']} "
        f"dengan total biaya sebesar "
        f"<b>Rp {ui.angka(terbaik['Total Biaya Risiko (Rp)'], 0)}</b>. "
        f"Stok mencukupi selama "
        f"<b>{ui.angka(terbaik['Tingkat Layanan (%)'], 1)}%</b> hari, "
        f"memenuhi <b>{ui.angka(terbaik['Fill Rate (%)'], 1)}%</b> "
        f"total permintaan, dan menghasilkan "
        f"<b>{ui.angka(terbaik['Barang Terbuang (kg)'], 2)} kg</b> "
        f"bahan terbuang.",
        "ok",
    )

    st.caption(
        "Hasil merupakan estimasi berdasarkan parameter dan skenario "
        "simulasi yang dipilih, bukan jaminan hasil operasional sebenarnya."
    )

    # =========================================================
    # 6. TABEL RINGKASAN HASIL
    # =========================================================

    st.markdown("##### Ringkasan Perbandingan Kebijakan")

    kol_tampil = [
        "Kebijakan",
        "Tingkat Layanan (%)",
        "Fill Rate (%)",
        "Barang Terbuang (kg)",
        "Total Biaya Risiko (Rp)",
    ]

    df_ringkasan = hasil[kol_tampil].rename(
        columns={
            "Tingkat Layanan (%)": "Hari dengan Stok Cukup (%)",
            "Fill Rate (%)": "Permintaan Terpenuhi (%)",
            "Barang Terbuang (kg)": "Bahan Terbuang (kg)",
            "Total Biaya Risiko (Rp)": "Total Biaya (Rp)",
        }
    )

    fmt_s = {
        "Hari dengan Stok Cukup (%)": (
            st.column_config.NumberColumn(format="%.1f%%")
        ),
        "Permintaan Terpenuhi (%)": (
            st.column_config.NumberColumn(format="%.1f%%")
        ),
        "Bahan Terbuang (kg)": (
            st.column_config.NumberColumn(format="%.2f")
        ),
        "Total Biaya (Rp)": (
            st.column_config.NumberColumn(format="Rp %.0f")
        ),
    }

    ui.tampil_df(
        df_ringkasan,
        hide_index=True,
        column_config=fmt_s,
    )

    # =========================================================
    # 7. GRAFIK PERBANDINGAN
    # =========================================================

    st.markdown("### Detail Hasil Simulasi")

    g1, g2 = st.columns(2)

    # ---------------------------------------------------------
    # GRAFIK 1: KETERSEDIAAN STOK DAN PEMENUHAN PERMINTAAN
    # ---------------------------------------------------------

    with g1:
        st.markdown(
            "##### Ketersediaan Stok & Permintaan Terpenuhi"
        )

        fig_tr = go.Figure()

        fig_tr.add_bar(
            x=hasil["Kebijakan"],
            y=hasil["Tingkat Layanan (%)"],
            name="Hari dengan Stok Cukup",
            marker_color="#2563EB",
        )

        fig_tr.add_bar(
            x=hasil["Kebijakan"],
            y=hasil["Fill Rate (%)"],
            name="Permintaan Terpenuhi",
            marker_color="#0891B2",
        )

        fig_tr.update_layout(
            barmode="group",
            yaxis_title="Persentase (%)",
            yaxis_range=[0, 105],
            xaxis_title="Kebijakan Stok",
            legend_title="Indikator",
            margin=dict(t=30, b=30),
        )

        ui.tampil_grafik(
            fig_tr,
            "sim_layanan",
        )

        st.caption(
            "Memperlihatkan seberapa sering stok tersedia dan "
            "seberapa besar total permintaan yang berhasil dipenuhi. "
            "Semakin tinggi persentasenya, semakin baik pelayanan stok."
        )

    # ---------------------------------------------------------
    # GRAFIK 2: BAHAN TERBUANG DAN RATA-RATA PERSEDIAAN
    # ---------------------------------------------------------

    with g2:
        st.markdown(
            "##### Bahan Terbuang & Rata-rata Persediaan"
        )

        fig_w = go.Figure()

        fig_w.add_bar(
            x=hasil["Kebijakan"],
            y=hasil["Barang Terbuang (kg)"],
            name="Bahan Terbuang",
            marker_color="#DC2626",
        )

        fig_w.add_bar(
            x=hasil["Kebijakan"],
            y=hasil["Rata-rata Stok (kg)"],
            name="Rata-rata Persediaan",
            marker_color="#D97706",
        )

        fig_w.update_layout(
            barmode="group",
            yaxis_title="Berat (kg)",
            xaxis_title="Kebijakan Stok",
            legend_title="Indikator",
            margin=dict(t=30, b=30),
        )

        ui.tampil_grafik(
            fig_w,
            "sim_waste",
        )

        st.caption(
            "Memperlihatkan jumlah bahan yang terbuang dan "
            "rata-rata persediaan yang disimpan. Bahan terbuang "
            "yang lebih sedikit menunjukkan pemborosan yang lebih rendah."
        )
