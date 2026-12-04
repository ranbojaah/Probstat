"""Halaman Perencanaan Pengadaan yang ringkas dan mudah digunakan oleh pengguna awam."""
from __future__ import annotations

from datetime import date

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import config as cfg
from core import cache
from core import permintaan as perm_mod
from core import procurement as proc
from core import shelf_life as sl
from database import db
from ui import components as ui


def render() -> None:
    ui.page_header(
        "Perencanaan Pengadaan",
        "Pilih bahan, lokasi simpan, dan hari untuk langsung melihat saran jumlah pembelian.",
    )
    if "notif_pengadaan" in st.session_state:
        st.success(st.session_state.pop("notif_pengadaan"))

    produk, _, tabel_ref = cache.get_reference()
    df_kg = cache.get_permintaan_kg()
    peta_pid = db.peta_item_ke_produk_id()
    label_prod = dict(zip(produk["produk_id"], produk["label"]))

    # 1. Pilihan bahan utama (ringkas); 661 produk FoodKeeper lainnya muncul bila dicentang
    opsi_utama = [
        ("ayam", "Ayam"),
        ("lamm", "Domba (Lamb)"),
        ("steak", "Daging Sapi (Steak)"),
        ("koefte", "Daging Giling (Koefte)"),
        ("daging", "Daging Total (Lamb + Steak + Koefte)"),
    ]
    param_db = db.daftar_parameter_item()
    item_ada = {k for k, _ in opsi_utama}
    for _, r in param_db.iterrows():
        it = str(r["item"])
        if it not in item_ada:
            opsi_utama.append((it, f"{it.title()} (Kustom)"))
            item_ada.add(it)

    tampil_semua = st.checkbox("Tampilkan bahan lain dari daftar FoodKeeper (Mode Manual)", value=False)
    if tampil_semua:
        for _, r in produk.iterrows():
            pid = int(r["produk_id"])
            if pid not in peta_pid.values():
                opsi_utama.append((f"fk_{pid}", f"{r['label']} · {r['kategori']}"))

    konteks = st.session_state.pop("prediksi_ke_pengadaan", None)
    if konteks:
        st.session_state["pengadaan_bahan"] = konteks["item"] if konteks["item"] in dict(opsi_utama) else opsi_utama[0][0]
        st.session_state["pengadaan_hari"] = konteks["hari"]
        st.info(f"Prediksi sebelumnya: {konteks['total']:.1f} {konteks['satuan']} selama {konteks['horizon']} hari. Saran beli di sini dihitung terpisah berdasarkan stok, pola historis, pemasok dan masa simpan.")
    peta_label = dict(opsi_utama)
    c1, c2, c3 = st.columns([2, 1.2, 1.2])
    pilihan = c1.selectbox("Bahan baku", [k for k, _ in opsi_utama], format_func=lambda k: peta_label[k], key="pengadaan_bahan")
    lokasi = c2.selectbox("Lokasi penyimpanan", list(cfg.LOKASI), index=1)
    hari_pesan = c3.selectbox("Hari pemesanan", cfg.HARI_ID, index=date.today().weekday(), key="pengadaan_hari")

    # Tentukan produk_id & mode (Data vs Manual)
    if pilihan.startswith("fk_"):
        pid_aktif = int(pilihan.split("_")[1])
        item_kode = label_prod[pid_aktif].split(" (")[0].lower()
        cfg_item = db.get_parameter_item(item_kode)
    else:
        item_kode = pilihan
        cfg_item = db.get_parameter_item(item_kode)
        pid_aktif = int(cfg_item["produk_id"]) if (cfg_item and pd.notna(cfg_item.get("produk_id"))) else peta_pid.get(item_kode, 40)

    kol_kg = f"{item_kode}_kg"
    punya_data = (not df_kg.empty) and (kol_kg in df_kg.columns) and (
        item_kode in ("ayam", "lamm", "steak", "koefte", "daging")
        or (cfg_item is not None and cfg_item.get("mode_permintaan") == "data")
    )
    mode_manual = not punya_data
    sumber_mode = "asumsi" if mode_manual else "data"

    info_sup = db.info_pemasok_untuk_item(item_kode)
    info_ms = sl.masa_simpan_produk(tabel_ref, pid_aktif, lokasi)
    ms_default = float(info_ms["min_hari"]) if pd.notna(info_ms["min_hari"]) and info_ms["min_hari"] > 0 else 2.0
    stok_db, pipe_db = db.stok_dan_pipeline_kg(item_kode, lokasi=lokasi)

    # Form singkat khusus Mode Manual (hanya tampil bila bahan belum punya data permintaan)
    profil_pinjam = None
    if mode_manual:
        ui.callout(
            "<b>Mode Manual (Asumsi Pengguna):</b> Bahan ini belum memiliki riwayat penjualan. "
            "Masukkan perkiraan pemakaian harian agar saran pembelian bisa dihitung.",
            "warn",
        )
        m1, m2, m3 = st.columns([1.4, 1.4, 1.4])
        mean_manual = m1.number_input(
            "Perkiraan pemakaian (kg/hari)", min_value=0.0,
            value=float((cfg_item or {}).get("mean_manual_kg_hari") or 4.0), step=0.5,
        )
        cv_manual = m2.slider(
            "Tingkat fluktuasi harian (CV)", min_value=0.10, max_value=0.60,
            value=float(np.clip(float((cfg_item or {}).get("cv_manual") or cfg.CV_DEFAULT_MANUAL), 0.10, 0.60)), step=0.01,
            help="Default 0,30 dari variasi permintaan daging restoran.",
        )
        pakai_prof = m3.checkbox("Ikuti pola ramai akhir pekan", value=bool((cfg_item or {}).get("pakai_profil_hari", 0)))
        if pakai_prof and not df_kg.empty:
            profil_pinjam = perm_mod.profil_hari_rasio(df_kg, "daging_porsi")
        if st.button("Simpan perkiraan bahan ini", icon=":material/save:"):
            db.simpan_parameter_item(
                item_kode, pid_aktif, gram_per_porsi=200.0,
                tingkat_layanan=float((cfg_item or {}).get("tingkat_layanan", 0.95)),
                mode_permintaan="manual", mean_manual_kg_hari=mean_manual,
                cv_manual=cv_manual, pakai_profil_hari=int(pakai_prof),
            )
            st.session_state["notif_pengadaan"] = f"Perkiraan untuk '{item_kode}' disimpan."
            st.rerun()
        param_hari = proc.parameter_manual(mean_manual, cv=cv_manual, profil_hari=profil_pinjam)
        res_rasio = None
    else:
        param_hari = proc.parameter_per_hari(df_kg, kol_kg)
        res_rasio = proc.rasio_residual_harian(df_kg, kol_kg)

    # Pengaturan lanjutan disembunyikan agar layar utama tetap bersih
    with st.expander("Sesuaikan pengaturan (masa simpan, waktu kirim, stok saat ini)"):
        a1, a2, a3 = st.columns(3)
        masa_simpan = a1.number_input(
            "Masa simpan aman (hari)", min_value=0.5, max_value=365.0, value=float(ms_default), step=0.5,
            key=f"masa_simpan_pengadaan:{pid_aktif}:{lokasi}:{ms_default}",
            help=f"Acuan USDA FoodKeeper ({lokasi}): {info_ms['rentang_teks']}.",
        )
        L_hari = a2.number_input(f"Waktu kirim pemasok (hari)", min_value=0.5, max_value=30.0,
                                 value=float(info_sup["lead_time_rata"]), step=0.5)
        layanan_pct = a3.slider("Target stok selalu tersedia (%)", min_value=80, max_value=99,
                                value=int(round(float((cfg_item or {}).get("tingkat_layanan", 0.95)) * 100)), step=1)
        b1, b2, b3, b4 = st.columns(4)
        std_L = b1.number_input("Variasi waktu kirim (hari)", min_value=0.0, max_value=10.0,
                                value=float(info_sup["lead_time_std"]), step=0.1)
        R_hari = b2.number_input("Jarak cek stok (hari)", min_value=0.5, max_value=14.0, value=1.0, step=0.5)
        stok_sekarang = b3.number_input("Stok tersedia (kg)", min_value=0.0, value=float(stok_db), step=0.5)
        pipeline_kg = b4.number_input("Pesanan sedang dikirim (kg)", min_value=0.0, value=float(pipe_db), step=0.5)

    tingkat_layanan = layanan_pct / 100.0

    # Hitung rencana pengadaan mingguan
    tbl_minggu, info_p = proc.tabel_perencanaan_mingguan(
        param_hari, L_hari=L_hari, R_hari=R_hari, tingkat_layanan=tingkat_layanan,
        masa_simpan_hari=masa_simpan, std_L=std_L, residual_rasio=res_rasio,
        stok_sekarang=stok_sekarang, pipeline_kg=pipeline_kg, moq_kg=float(info_sup["moq_kg"]),
    )
    baris_h = tbl_minggu[tbl_minggu["Hari"] == hari_pesan].iloc[0]
    qty_saran = float(baris_h["Jumlah Pesan q (kg)"])
    rop_h = float(baris_h["ROP (kg)"])
    scap_h = float(baris_h["Stok Maks S_cap (kg)"])
    mean_h = float(baris_h["Mean (kg)"])

    # 2. Ringkasan 4 angka utama yang langsung dipahami pengguna awam
    st.markdown(f"**Ringkasan untuk {peta_label[pilihan]} ({hari_pesan}, {lokasi})** &nbsp; {ui.lencana_sumber(sumber_mode)}",
                unsafe_allow_html=True)
    ui.kpi_grid([
        dict(label="Saran jumlah beli", value=f"{ui.angka(qty_saran, 1)} kg",
             hint="Sudah memperhitungkan stok & batas basi", tone="info" if qty_saran > 0 else "aman"),
        dict(label="Stok saat ini", value=f"{ui.angka(stok_sekarang, 1)} kg",
             hint=f"+ {ui.angka(pipeline_kg, 1)} kg pesanan dalam perjalanan",
             tone="kritis" if (stok_sekarang + pipeline_kg) < rop_h else "aman"),
        dict(label="Batas pesan ulang (ROP)", value=f"{ui.angka(rop_h, 1)} kg",
             hint=f"Pemakaian rata-rata {hari_pesan}: {ui.angka(mean_h, 1)} kg", tone="segera"),
        dict(label="Batas maksimal (anti basi)", value=f"{ui.angka(scap_h, 1)} kg",
             hint=f"Masa simpan aman: {masa_simpan:g} hari ({lokasi})", tone="info"),
    ])

    for w in info_p["peringatan"]:
        ui.callout(f"<b>Perhatian:</b> {w}", "warn")

    # 3. Aksi Buat Pesanan (1 baris ringkas)
    p1, p2, p3 = st.columns([1.4, 2, 1.6])
    qty_pesan = p1.number_input(
        "Jumlah dipesan (kg)", min_value=0.0, value=round(qty_saran, 2), step=0.5,
        key=f"jumlah_pesan:{item_kode}:{lokasi}:{hari_pesan}:{qty_saran:.2f}",
    )
    p2.markdown("<div style='height:1.75rem'></div>", unsafe_allow_html=True)
    if p2.button(f"Buat Pesanan ke {info_sup['nama_pemasok']}", type="primary",
                 icon=":material/shopping_cart:", disabled=qty_pesan <= 0, use_container_width=True):
        pid_order = db.buat_pesanan(item_kode, qty_pesan, pemasok_id=info_sup["pemasok_id"])
        st.session_state["notif_pengadaan"] = (
            f"Pesanan #{pid_order} ({qty_pesan:.2f} kg {item_kode}) berhasil dibuat. "
            "Terima barang di halaman Inventaris saat pesanan tiba."
        )
        st.rerun()
    p3.markdown("<div style='height:1.75rem'></div>", unsafe_allow_html=True)
    with p3:
        ui.link_halaman("pemasok", "Lihat Pemasok & Pesanan", ":material/local_shipping:")

    # 4. Detail lanjutan (terlipat rapi agar tidak membingungkan pengguna awam)
    with st.expander("Lihat jadwal mingguan, grafik & perkiraan bulanan"):
        tampil_m = tbl_minggu[["Hari", "Mean (kg)", "SS Normal (kg)", "SS Empiris (kg)", "ROP (kg)",
                               "Stok Maks S_cap (kg)", "Jumlah Pesan q (kg)", "Catatan"]].rename(columns={
            "Mean (kg)": "Rata-rata/hari (kg)",
            "SS Normal (kg)": "Stok Pengaman Normal (kg)",
            "SS Empiris (kg)": "Stok Pengaman Empiris (kg)",
            "ROP (kg)": "Batas Pesan Ulang (kg)",
            "Stok Maks S_cap (kg)": "Batas Anti Basi (kg)",
            "Jumlah Pesan q (kg)": "Saran Beli (kg)",
        })
        ui.tampil_df(tampil_m, hide_index=True,
                     column_config={c: st.column_config.NumberColumn(format="%.2f")
                                    for c in tampil_m.columns if "(kg)" in c})

        fig_p = go.Figure()
        fig_p.add_bar(x=tbl_minggu["Hari"], y=tbl_minggu["Mean (kg)"], name="Rata-rata Pemakaian (kg)", marker_color="#93C5FD")
        fig_p.add_scatter(x=tbl_minggu["Hari"], y=tbl_minggu["ROP (kg)"], mode="lines+markers", name="Batas Pesan Ulang (ROP)", line_color="#2563EB")
        fig_p.add_scatter(x=tbl_minggu["Hari"], y=tbl_minggu["Stok Maks S_cap (kg)"], mode="lines+markers",
                          name="Batas Anti Basi (S_cap)", line=dict(color="#DC2626", dash="dash"))
        fig_p.update_layout(xaxis_title="Hari dalam minggu", yaxis_title="Kilogram (kg)")
        ui.tampil_grafik(fig_p, "pengadaan_grafik")

        st.markdown("##### Perkiraan Kebutuhan Bulanan (30 Hari)")
        faktor_ev_bln = st.number_input("Faktor pengali event bulanan (mis. 1,20 untuk Ramadan/akhir tahun)",
                                        min_value=0.5, max_value=3.0, value=1.0, step=0.05)
        rata_harian_total = float(param_hari["mean"].mean())
        frek = int(np.ceil(30.0 / max(1.0, masa_simpan)))
        if not mode_manual:
            tbl_idx, _ = perm_mod.indeks_musiman_bulanan(df_kg, kol_kg)
            kal_baris = [{
                "Bulan": rb["Bulan"],
                "Indeks Musiman": round(float(rb["Indeks Musiman"]), 2),
                "Kebutuhan (kg/bulan)": round(rata_harian_total * 30.0 * float(rb["Indeks Musiman"]) * faktor_ev_bln, 1),
                "Frekuensi Belanja": f"Min. {frek}×/bulan (@ ≤ {masa_simpan:g} hr)",
            } for _, rb in tbl_idx.iterrows()]
            ui.tampil_df(pd.DataFrame(kal_baris), hide_index=True)
        else:
            butuh_30 = rata_harian_total * 30.0 * faktor_ev_bln
            st.info(f"Perkiraan kebutuhan 30 hari: **{ui.angka(butuh_30, 1)} kg/bulan** "
                    f"(minimal **{frek}× pengiriman/bulan** agar tidak melewati masa simpan {masa_simpan:g} hari).")

    with st.expander(f"Analisis biaya (Newsvendor) & rumus perhitungan ({hari_pesan})"):
        nv1, nv2 = st.columns(2)
        cu_val = nv1.number_input("Biaya kehabisan stok Cu (Rp/kg)", min_value=1000.0,
                                  value=float((cfg_item or {}).get("biaya_kurang_per_kg") or 60000.0), step=5000.0)
        co_val = nv2.number_input("Biaya bahan busuk Co (Rp/kg)", min_value=1000.0,
                                  value=float((cfg_item or {}).get("biaya_lebih_per_kg") or 40000.0), step=5000.0)
        nv = proc.newsvendor(mean_h, float(baris_h["Std (kg)"]), cu_val, co_val)
        nvk1, nvk2, nvk3 = st.columns(3)
        nvk1.metric("Critical Ratio (CR)", f"{nv['CR'] * 100:.1f}%")
        nvk2.metric("Skor-z (z_CR)", f"{nv['z_CR']:.3f}")
        nvk3.metric(f"Kuantitas Optimal Q* ({hari_pesan})", f"{ui.angka(nv['Q_star'], 2)} kg")

        sh = float(baris_h["Std (kg)"])
        z_v = info_p["z"]
        ss_v = float(baris_h["SS Normal (kg)"])
        s_v = float(baris_h["Target Stok S (kg)"])
        st.markdown("**Rumus & Substitusi Angka:**")
        st.latex(rf"SS = z\sqrt{{L\,s_h^2 + \bar{{d}}_h^2\,s_L^2}} = {z_v:.3f}\sqrt{{{L_hari:g}({sh:.2f})^2 + ({mean_h:.2f})^2({std_L:g})^2}} = {ss_v:.2f}\text{{ kg}}")
        st.latex(rf"ROP = \bar{{d}}_h L + SS = ({mean_h:.2f} \times {L_hari:g}) + {ss_v:.2f} = {rop_h:.2f}\text{{ kg}}")
        st.latex(rf"S = \sum_{{t=1}}^{{L+R}}\hat{{d}}_t + z\,s_h\sqrt{{L+R}} = {s_v:.2f}\text{{ kg}}, \qquad "
                 rf"S_{{cap}} = \sum_{{t=1}}^{{m={masa_simpan:g}}}\hat{{d}}_t = {scap_h:.2f}\text{{ kg}}")
        st.latex(rf"q = \max\bigl(0,\ \min(S, S_{{cap}}) - I - I_{{pipeline}}\bigr) = "
                 rf"\max\bigl(0,\ \min({s_v:.2f}, {scap_h:.2f}) - {stok_sekarang:.2f} - {pipeline_kg:.2f}\bigr) = {qty_saran:.2f}\text{{ kg}}")
        st.latex(rf"CR = \frac{{C_u}}{{C_u + C_o}} = {nv['CR']:.3f}, \qquad "
                 rf"Q^* = \bar{{d}}_h + z_{{CR}}\,s_h = {nv['Q_star']:.2f}\text{{ kg}}")
