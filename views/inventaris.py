from __future__ import annotations

from datetime import date, timedelta

import pandas as pd
import streamlit as st

import config as cfg
from core import cache
from core import reference as ref
from database import db
from ui import components as ui
from ui import tables

SEMUA = "Semua jenis"
TANPA_ITEM = "(tidak dikaitkan)"
SUHU_STANDAR = {"Suhu Ruang": 27.0, "Kulkas": 4.0, "Freezer": -18.0}

# Nama kolom tabel yang lebih mudah dipahami (hanya mengganti tampilan)
NAMA_KOLOM = {
    "FEFO": "Urutan Pakai",
    "Sisa (hari)": "Sisa Hari",
    "Umur (hari)": "Sudah Disimpan (hari)",
    "Est. Terbuang (kg)": "Perkiraan Terbuang (kg)",
}
KOLOM_TEKNIS = ["Suhu (°C)", "Sudah Disimpan (hari)"]


def _peringatan_suhu(lokasi: str, suhu: float) -> str | None:
    if lokasi == "Kulkas" and suhu > 5:
        return "Kulkas sebaiknya diatur 4 °C atau lebih dingin. Kalau lebih hangat, bahan bisa lebih cepat rusak."
    if lokasi == "Freezer" and suhu > -15:
        return "Freezer sebaiknya diatur −18 °C atau lebih dingin agar bahan awet."
    if lokasi in ("Kulkas", "Freezer") and suhu > 15:
        return "Suhu ini seperti suhu ruangan biasa. Coba cek lagi, apakah bahan benar disimpan di kulkas/freezer?"
    return None


def _form(judul: str, row: dict | None) -> None:
    produk, _, tabel = cache.get_reference()
    mode = "ubah" if row else "tambah"
    k = lambda s: f"{mode}_{s}"  # noqa: E731

    label = dict(zip(produk["produk_id"], produk["label"]))
    lok_num = (tabel[tabel["jenis"].isin(ref.JENIS_NUMERIK)]
               .groupby("produk_id")["lokasi"].apply(lambda s: ", ".join(s)).to_dict())

    # ---------- Langkah 1: bahan apa? ----------
    st.markdown("**1. Bahan apa yang masuk?**")
    kategori = st.selectbox(
        "Pilih kelompok bahan (supaya pencarian lebih cepat)",
        [SEMUA] + sorted(produk["kategori"].unique()), key=k("kat"),
    )
    pf = produk if kategori == SEMUA else produk[produk["kategori"] == kategori]
    ids = pf["produk_id"].tolist()
    idx = ids.index(int(row["produk_id"])) if row and pd.notna(row.get("produk_id")) and int(row["produk_id"]) in ids else 0
    pid = st.selectbox(
        "Jenis bahan",
        ids, index=idx,
        format_func=lambda i: label[i] if i in lok_num else f"{label[i]}  (isi tanggal kedaluwarsa di kemasan)",
        key=k("pid"),
        help="Klik lalu ketik untuk mencari. Daftar ini memakai nama bahasa Inggris.",
    )
    nama = st.text_input(
        "Nama di toko/warung Anda (boleh dikosongkan)",
        value=(row["nama"] or "") if row else "", key=k("nama"),
        placeholder="Contoh: Ayam potong dari Pak Budi",
    )

    # ---------- Langkah 2: berapa banyak? ----------
    st.markdown("**2. Berapa banyak?**")
    c1, c2 = st.columns(2)
    jumlah = c1.number_input("Jumlah", min_value=0.0, value=float(row["jumlah"]) if row else 5.0, step=0.5, key=k("jml"))
    satuan = c2.selectbox("Satuan", cfg.SATUAN,
                          index=cfg.SATUAN.index(row["satuan"]) if row and row["satuan"] in cfg.SATUAN else 0, key=k("sat"))

    # ---------- Langkah 3: disimpan di mana? ----------
    st.markdown("**3. Disimpan di mana?**")
    lokasi_opts = list(cfg.LOKASI)
    lokasi = st.radio("Tempat penyimpanan", lokasi_opts, horizontal=True,
                      index=lokasi_opts.index(row["lokasi"]) if row else 1, key=k("lok"))

    r = tabel[(tabel["produk_id"] == pid) & (tabel["lokasi"] == lokasi)]
    if not r.empty:
        if r.iloc[0]["jenis"] in ref.JENIS_NUMERIK:
            st.info(f"Di **{lokasi}**, bahan ini biasanya tahan sekitar **{r.iloc[0]['rentang_teks']}** sejak diterima.")
        else:
            st.warning(ref.CATATAN_JENIS.get(r.iloc[0]["jenis"], "Belum ada patokan masa simpan.")
                       + " Centang tanggal kedaluwarsa di bawah supaya sisa waktunya bisa dihitung.")

    # ---------- Langkah 4: kapan? ----------
    st.markdown("**4. Kapan bahan diterima?**")
    tgl = st.date_input("Tanggal diterima", value=pd.Timestamp(row["tanggal_diterima"]).date() if row else date.today(),
                        max_value=date.today(), format="DD/MM/YYYY", key=k("tgl"))
    ada = st.checkbox("Di kemasan ada tulisan tanggal kedaluwarsa",
                      value=bool(row and pd.notna(row["tanggal_kedaluwarsa_aktual"])), key=k("ada"))
    kedaluwarsa = None
    if ada:
        awal = (pd.Timestamp(row["tanggal_kedaluwarsa_aktual"]).date()
                if row and pd.notna(row["tanggal_kedaluwarsa_aktual"]) else date.today() + timedelta(days=7))
        kedaluwarsa = st.date_input("Tanggal kedaluwarsa (lihat di kemasan)", value=awal, format="DD/MM/YYYY", key=k("exp"))

    # ---------- Pengaturan tambahan (jarang dipakai) ----------
    with st.expander("Pengaturan tambahan (boleh dilewati)"):
        suhu_default = float(row["suhu_c"]) if row and pd.notna(row["suhu_c"]) else SUHU_STANDAR[lokasi]
        suhu = st.number_input("Suhu tempat penyimpanan (°C)", value=suhu_default, step=1.0, key=k(f"suhu_{lokasi}"),
                               help="Biarkan apa adanya kalau tidak tahu. Angka sudah disesuaikan dengan tempat penyimpanan.")
        opsi_item = [TANPA_ITEM] + list(cfg.ITEM_KE_PRODUK_ID.keys())
        item_awal = row.get("item") if (row and row.get("item") in opsi_item) else TANPA_ITEM
        item_pil = st.selectbox("Hubungkan ke menu/bahan utama di halaman Rencana Belanja", opsi_item,
                                index=opsi_item.index(item_awal), key=k("item"),
                                help="Supaya stok ini ikut dihitung saat aplikasi menyarankan kapan harus belanja lagi.")
        catatan = st.text_input("Catatan", value=(row["catatan"] or "") if row else "", key=k("cat"),
                                placeholder="Contoh: dibeli dari pasar pagi")
    w = _peringatan_suhu(lokasi, suhu)
    if w:
        st.warning(w)

    # ---------- Tombol ----------
    b1, b2 = st.columns(2)
    if b1.button("Simpan", type="primary", key=k("simpan"), use_container_width=True):
        if jumlah <= 0:
            st.error("Jumlah harus lebih dari 0.")
            return
        if kedaluwarsa and kedaluwarsa < tgl:
            st.error("Tanggal kedaluwarsa tidak boleh lebih awal dari tanggal diterima.")
            return
        nama_final = nama.strip() or label[pid].split(" (")[0]
        item_val = None if item_pil == TANPA_ITEM else item_pil
        if row:
            db.ubah_bahan(int(row["id"]), nama_final, int(pid), jumlah, satuan, lokasi, suhu, tgl, kedaluwarsa, catatan.strip(), item=item_val)
        else:
            db.tambah_bahan(nama_final, int(pid), jumlah, satuan, lokasi, suhu, tgl, kedaluwarsa, catatan.strip(), item=item_val)
        st.session_state["notif"] = f"Berhasil disimpan: {nama_final}."
        st.rerun()
    if b2.button("Batal", key=k("batal"), use_container_width=True):
        st.rerun()


@st.dialog("Tambah bahan baru")
def dialog_tambah() -> None:
    _form("Tambah", None)


@st.dialog("Ubah data bahan")
def dialog_ubah(row: dict) -> None:
    _form("Ubah", row)


@st.dialog("Hapus bahan dari daftar?")
def dialog_hapus(daftar: list[tuple[int, str]]) -> None:
    if len(daftar) == 1:
        st.write(f"**{daftar[0][1]}** akan dihapus dari daftar stok dan tidak bisa dikembalikan.")
    else:
        st.write(f"**{len(daftar)} bahan** berikut akan dihapus dari daftar stok dan tidak bisa dikembalikan:")
        st.markdown("\n".join(f"- {nama}" for _, nama in daftar))
    st.caption("Kalau bahan ini habis dipakai atau rusak, lebih baik pilih tombol “Sudah habis dipakai” atau “Buang: rusak/busuk” agar tercatat.")
    a, b = st.columns(2)
    if a.button("Ya, hapus", type="primary", key="hapus_ya", use_container_width=True):
        for id_, _ in daftar:
            db.hapus_bahan(int(id_))
        st.session_state["notif"] = f"{len(daftar)} bahan sudah dihapus dari daftar."
        st.rerun()
    if b.button("Tidak jadi", key="hapus_batal", use_container_width=True):
        st.rerun()


def _muat_contoh() -> int:
    """Muat stok contoh (ayam, domba, steak, daging giling) serta bahan pendukung lainnya."""
    contoh_tetap = [
        ("Ayam (Batch Lama)", 118, "ayam", "Kulkas", 1, 3.5, "kg"),
        ("Ayam (Batch Baru)", 118, "ayam", "Kulkas", 0, 5.0, "kg"),
        ("Domba / Lamb", 51, "lamm", "Kulkas", 2, 4.5, "kg"),
        ("Daging Sapi / Steak", 40, "steak", "Kulkas", 1, 6.0, "kg"),
        ("Daging Giling / Koefte", 43, "koefte", "Kulkas", 1, 3.0, "kg"),
    ]
    n = 0
    for nama, pid, item_k, lok, hari, jml, sat in contoh_tetap:
        db.tambah_bahan(nama, pid, jml, sat, lok, 4.0, date.today() - timedelta(days=hari), None, "Contoh data", item=item_k)
        n += 1

    produk, _, tabel = cache.get_reference()
    tambahan = [("Yogurt", "Yogurt", "Kulkas", 9, 1.0, "kg"), ("Eggs (in shell)", "Telur", "Kulkas", 10, 2.0, "kg"),
                ("Tofu", "Tahu", "Kulkas", 5, 1.5, "kg"), ("Shrimp, crayfish", "Udang", "Kulkas", 0, 1.0, "kg")]
    for token, nama, lok, hari, jml, sat in tambahan:
        cand = produk[produk["label"].str.contains(token, case=False, regex=False)]["produk_id"]
        ok = tabel[(tabel["produk_id"].isin(cand)) & (tabel["lokasi"] == lok) & (tabel["jenis"].isin(ref.JENIS_NUMERIK))]
        if not ok.empty:
            db.tambah_bahan(nama, int(ok.iloc[0]["produk_id"]), jml, sat, lok, 4.0,
                            date.today() - timedelta(days=hari), None, "Contoh data")
            n += 1
    return n


def _panel_pesanan_datang() -> None:
    """Panel untuk mencatat barang pesanan yang sudah tiba."""
    pes_aktif = db.daftar_pesanan(status="dipesan")
    if pes_aktif.empty:
        return
    with st.expander(f"📦 Ada {len(pes_aktif)} pesanan yang belum diterima. Sudah sampai?", expanded=True):
        st.caption("Kalau barang sudah tiba, pilih pesanannya lalu klik “Barang sudah datang”. Stok akan bertambah otomatis.")
        ui.tampil_df(pes_aktif.rename(columns={
            "id": "No. Pesanan", "tanggal_pesan": "Tanggal Pesan", "nama_pemasok": "Pemasok",
            "item": "Bahan", "jumlah_kg": "Jumlah (kg)",
        }).drop(columns=["status"], errors="ignore"), hide_index=True)
        tp1, tp2, tp3 = st.columns([2, 1.2, 1.5])
        id_terima = tp1.selectbox(
            "Pesanan mana yang sudah datang?", pes_aktif["id"].tolist(),
            format_func=lambda i: f"Pesanan #{i}: {pes_aktif[pes_aktif['id'] == i]['item'].iloc[0]} ({pes_aktif[pes_aktif['id'] == i]['jumlah_kg'].iloc[0]} kg)",
        )
        lok_terima = tp2.selectbox("Disimpan di", list(cfg.LOKASI), index=1, key="lok_terima")
        tp3.write("")
        if tp3.button("Barang sudah datang", type="primary", icon=":material/download_done:", use_container_width=True):
            db.terima_pesanan(int(id_terima), lokasi=lok_terima, suhu_c=SUHU_STANDAR[lok_terima])
            st.session_state["notif"] = f"Pesanan #{id_terima} sudah masuk ke stok di {lok_terima}."
            st.rerun()


def _ringkasan(ev: pd.DataFrame) -> None:
    """Kartu ringkasan: jumlah stok per status, supaya kondisi dapur terlihat sekilas."""
    if ev.empty:
        return
    hitung = ev["status"].value_counts()
    status_ada = [s for s in cfg.STATUS_URUT if hitung.get(s, 0) > 0][:5]
    kolom = st.columns(len(status_ada) + 1)
    kolom[0].metric("Total stok", f"{len(ev)} batch")
    for kol, s in zip(kolom[1:], status_ada):
        kol.metric(str(s), int(hitung[s]))


def render() -> None:
    ui.page_header(
        "Stok Bahan",
        "Catat bahan yang masuk dan lihat mana yang harus dipakai lebih dulu supaya tidak terbuang.",
    )
    if "notif" in st.session_state:
        st.success(st.session_state.pop("notif"))

    _panel_pesanan_datang()

    ev = cache.get_evaluasi()

    # ---------- Tombol utama ----------
    tb1, tb2, tb3 = st.columns([1.4, 1.8, 3.5])
    if tb1.button("Tambah bahan", type="primary", icon=":material/add:", use_container_width=True):
        dialog_tambah()
    if tb2.button("Coba pakai contoh", icon=":material/science:", use_container_width=True,
                  help="Mengisi daftar dengan data contoh agar Anda bisa mencoba aplikasi ini."):
        st.session_state["notif"] = f"{_muat_contoh()} bahan contoh ditambahkan."
        st.rerun()
    with tb3:
        ui.link_halaman("prediksi", "Lihat perkiraan masa simpan", ":material/schedule:")

    # ---------- Kondisi kosong (pengguna baru) ----------
    if ev.empty:
        ui.empty_state(
            "Belum ada bahan yang dicatat",
            "Klik “Tambah bahan” untuk mulai mencatat, atau “Coba pakai contoh” untuk melihat cara kerjanya.",
        )
        return

    _ringkasan(ev)

    # ---------- Cari & saring ----------
    cari = st.text_input("Cari bahan", placeholder="Ketik nama bahan, misalnya: ayam, telur, tahu…")
    with st.expander("Saring daftar (berdasarkan jenis, tempat simpan, atau kondisi)"):
        f1, f2, f3 = st.columns(3)
        fk = f1.multiselect("Jenis bahan", sorted(ev["kategori"].unique()))
        fl = f2.multiselect("Tempat simpan", list(cfg.LOKASI))
        fs = f3.multiselect("Kondisi", list(cfg.STATUS_URUT))
    v = ev
    if cari:
        m = (v["nama"].str.contains(cari, case=False, regex=False)
             | v["kategori"].str.contains(cari, case=False, regex=False)
             | v["item"].fillna("").str.contains(cari, case=False, regex=False))
        v = v[m]
    if fk:
        v = v[v["kategori"].isin(fk)]
    if fl:
        v = v[v["lokasi"].isin(fl)]
    if fs:
        v = v[v["status"].isin(fs)]
    v = v.sort_values("urutan_prioritas").reset_index(drop=True)  # paling perlu dipakai di atas

    # ---------- Tabel ----------
    t = tables.tabel_tampil(v).rename(columns=NAMA_KOLOM)
    st.subheader("Daftar stok")
    st.caption(f"Menampilkan {len(v)} dari {len(ev)} bahan. Bahan paling atas **sebaiknya dipakai lebih dulu**. "
               "Centang satu atau beberapa baris untuk mengubah atau mencatatnya.")
    pilih = []
    if t.empty:
        ui.empty_state("Tidak ada bahan yang cocok", "Coba ganti kata pencarian atau hapus saringan.")
    else:
        detail = st.toggle("Tampilkan kolom lengkap (suhu & lama disimpan)", value=False)
        kolom = [c for c in t.columns if c != "id" and (detail or c not in KOLOM_TEKNIS)]
        cc = {
            "Suhu (°C)": st.column_config.NumberColumn(format="%.1f"),
            "Sudah Disimpan (hari)": st.column_config.NumberColumn(format="%d"),
            "Sisa Hari": st.column_config.NumberColumn(format="%d", help="Berapa hari lagi bahan ini masih aman dipakai."),
            "Urutan Pakai": st.column_config.NumberColumn(format="#%d", help="Nomor 1 = pakai duluan, untuk bahan yang sama dan tempat simpan yang sama."),
            "Perkiraan Terbuang (kg)": st.column_config.NumberColumn(format="%.2f", help="Perkiraan jumlah yang akan terbuang jika bahan ini tidak sempat terpakai."),
        }
        event = ui.tampil_df(ui.warnai_status(t), hide_index=True, on_select="rerun", selection_mode="multi-row",
                             key="tabel_inv", column_order=kolom, column_config=cc)
        pilih = event.selection.rows if event is not None else []

    # ---------- Aksi untuk bahan yang dipilih ----------
    if pilih:
        terpilih = v.iloc[pilih]
        banyak = len(terpilih) > 1
        if banyak:
            st.markdown(f"##### {len(terpilih)} bahan dipilih")
            st.caption(", ".join(terpilih["nama"].astype(str).tolist()))
        else:
            st.markdown(f"##### Bahan dipilih: **{terpilih.iloc[0]['nama']}**")
        st.caption("Apa yang ingin Anda lakukan?")
        a, b, c_habis, d_busuk = st.columns(4)
        if a.button("Ubah data", icon=":material/edit:", use_container_width=True, disabled=banyak,
                    help="Ubah data hanya bisa untuk satu bahan. Pilih satu baris saja." if banyak else None):
            r = terpilih.iloc[0]
            dialog_ubah({k: (None if pd.isna(r[k]) else r[k]) for k in [
                "id", "nama", "produk_id", "item", "jumlah", "satuan", "lokasi", "suhu_c",
                "tanggal_diterima", "tanggal_kedaluwarsa_aktual", "catatan"]})
        if b.button("Hapus", icon=":material/delete:", use_container_width=True,
                    help="Hapus karena salah catat. Jangan dipakai untuk bahan yang habis atau rusak."):
            dialog_hapus([(int(r["id"]), r["nama"]) for _, r in terpilih.iterrows()])
        if c_habis.button("Sudah habis dipakai", icon=":material/check_circle:", use_container_width=True,
                          help="Bahan habis terpakai dengan baik. Dikeluarkan dari stok dan dicatat sebagai riwayat."):
            for _, r in terpilih.iterrows():
                db.catat_ke_historis(r["nama"], r["kategori"], r["lokasi"], r["suhu_c"], float(r["umur_hari"]), 0)
                db.hapus_bahan(int(r["id"]))
            st.session_state["notif"] = (f"{len(terpilih)} bahan dicatat sudah habis dipakai." if banyak
                                         else f"“{terpilih.iloc[0]['nama']}” dicatat sudah habis dipakai.")
            st.rerun()
        if d_busuk.button("Buang: rusak/busuk", icon=":material/warning:", use_container_width=True,
                          help="Bahan rusak atau busuk sebelum terpakai. Dikeluarkan dari stok dan dicatat agar perkiraan makin akurat."):
            for _, r in terpilih.iterrows():
                db.catat_ke_historis(r["nama"], r["kategori"], r["lokasi"], r["suhu_c"], float(r["umur_hari"]), 1)
                db.hapus_bahan(int(r["id"]))
            st.session_state["notif"] = (f"{len(terpilih)} bahan dicatat rusak/busuk dan dikeluarkan dari stok." if banyak
                                         else f"“{terpilih.iloc[0]['nama']}” dicatat rusak/busuk dan dikeluarkan dari stok.")
            st.rerun()
    elif not t.empty:
        st.info("Centang satu atau beberapa baris pada tabel di atas untuk mengubah, menghapus, atau mencatat bahan yang sudah habis/rusak.")

    st.markdown("---")
    ui.callout(
        "<b>Cara membaca daftar ini:</b> bahan di urutan paling atas adalah yang <b>paling cepat habis masa simpannya</b>, "
        "jadi pakai yang itu lebih dulu (sistem ini disebut FEFO). Kolom <i>Sisa Hari</i> menunjukkan berapa hari lagi bahan masih aman, "
        "dan <i>Perkiraan Terbuang</i> menunjukkan berapa kg yang mungkin tidak sempat terpakai."
    )
    with st.expander("Pengaturan lanjutan"):
        st.caption("Hati-hati: tombol di bawah menghapus seluruh daftar stok.")
        yakin = st.checkbox("Saya mengerti dan ingin menghapus semua bahan", key="yakin_hapus_semua")
        if st.button("Hapus semua bahan", disabled=not yakin):
            db.hapus_semua_bahan()
            st.session_state["notif"] = "Seluruh bahan sudah dihapus."
            st.rerun()