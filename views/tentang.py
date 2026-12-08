"""Halaman Tentang Aplikasi, Dosen Pembimbing, & Tim Pengembang."""
from __future__ import annotations

import base64
import html
from pathlib import Path

import streamlit as st

import config as cfg
from ui import components as ui

_DOSEN_FALLBACK = {
    "nama": "Dr. Muh. Asriadi AM, S.Pd., M.Pd.",
    "peran": "Dosen Pembimbing",
    "foto": "assets/team/dosen_asriadi.png",
}

_TIM_FALLBACK = [
    {"nama": "Natasya Ramadhani", "nim": "2403264", "foto": "assets/team/natasya.png"},
    {"nama": "Niranti Salmanabilah", "nim": "2401336", "foto": "assets/team/niranti.png"},
    {"nama": "Rasya Fadil Ardiano", "nim": "2400447", "foto": "assets/team/rasya.png"},
    {"nama": "Zahran Faiz Salman", "nim": "2404754", "foto": "assets/team/zahran.png"},
]


def _inisial(nama: str) -> str:
    bagian = [b for b in nama.strip().split() if b]
    if len(bagian) >= 2:
        return (bagian[0][0] + bagian[1][0]).upper()
    return (bagian[0][:2]).upper() if bagian else "TM"


def _foto_data_uri(rel_path: str | None) -> str | None:
    if not rel_path:
        return None
    p = Path(rel_path)
    if not p.is_absolute():
        p = cfg.BASE_DIR / rel_path
    if not p.exists():
        return None
    mime = "image/jpeg" if p.suffix.lower() in (".jpg", ".jpeg") else "image/png"
    b64 = base64.b64encode(p.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def _avatar_html(nama: str, foto: str | None, cls: str = "member-photo") -> str:
    uri = _foto_data_uri(foto)
    if uri:
        return f"<img class='{cls}' src='{uri}' alt='{html.escape(nama)}' />"
    return f"<div class='member-avatar'>{html.escape(_inisial(nama))}</div>"


def render() -> None:
    ui.page_header(
        "Tentang Aplikasi",
        "Informasi ringkas mengenai sistem, dosen pembimbing, tim pengembang, dan referensi dataset.",
    )

    dosen = getattr(cfg, "DOSEN_PEMBIMBING", _DOSEN_FALLBACK)
    st.markdown("##### Dosen Pembimbing")
    st.markdown(
        f"<div class='advisor-card'>"
        f"{_avatar_html(dosen['nama'], dosen.get('foto'), cls='advisor-photo')}"
        f"<div>"
        f"<span class='badge b-aman' style='margin-bottom:.35rem;'>{html.escape(dosen.get('peran', 'Dosen Pembimbing'))}</span>"
        f"<div class='member-name' style='font-size:1.08rem;'>{html.escape(dosen['nama'])}</div>"
        f"</div>"
        f"</div>",
        unsafe_allow_html=True,
    )

    st.markdown("##### Tim Pengembang")
    tim = getattr(cfg, "TIM_PENGEMBANG", _TIM_FALLBACK)
    kartu_tim = "".join(
        f"<div class='member-card'>"
        f"{_avatar_html(m['nama'], m.get('foto'), cls='member-photo')}"
        f"<div><div class='member-name'>{html.escape(m['nama'])}</div>"
        f"<div class='member-nim'>NIM {html.escape(m['nim'])}</div></div>"
        f"</div>"
        for m in tim
    )
    st.markdown(f"<div class='team-grid'>{kartu_tim}</div>", unsafe_allow_html=True)

    st.markdown("##### Tentang Sistem")
    st.markdown(
        "<div class='card'>"
        "<h4>Smart Food Inventory &amp; Supply Chain</h4>"
        "<p style='margin:0;color:#4B5563;font-size:.92rem;line-height:1.6;'>"
        "Sistem pendukung keputusan berbasis probabilitas dan statistika untuk menjaga ketersediaan bahan baku pangan "
        "yang mudah rusak (<i>perishable food supply chain</i>). Aplikasi ini menggabungkan pemantauan masa simpan "
        "dengan aturan prioritas <b>FEFO</b> (<i>First-Expired, First-Out</i>), peramalan permintaan harian, "
        "perhitungan <b>Safety Stock</b> &amp; <b>Reorder Point (ROP)</b> yang dibatasi masa simpan, serta evaluasi "
        "kebijakan persediaan melalui simulasi."
        "</p>"
        "</div>",
        unsafe_allow_html=True,
    )

    st.markdown("##### Referensi Dataset")
    st.markdown(
        "<div class='card'>"
        "<div class='prio'><div class='n'>1</div><div>"
        "<div class='t'>Dataset Permintaan Harian (Mendeley Data — CC BY 4.0)</div>"
        f"<div class='s'>{html.escape(cfg.SITASI_MENDELEY)}</div>"
        "</div></div>"
        "<div class='prio'><div class='n'>2</div><div>"
        "<div class='t'>Dataset Acuan Masa Simpan (USDA FoodKeeper)</div>"
        f"<div class='s'>{html.escape(cfg.SITASI_USDA)}</div>"
        "</div></div>"
        "</div>",
        unsafe_allow_html=True,
    )

    ui.disclaimer()
