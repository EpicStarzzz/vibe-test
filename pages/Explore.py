import streamlit as st

from components.filters import explore_filters
from components.item_card import item_grid
from database.supabase_client import ServiceError
from services import auth_service, item_service, request_service
from components.style import badge
from utils.helpers import (CONDITION_LABELS, TYPE_LABELS, price_label, rupiah, safe_html)
from utils.validators import validate_request
from datetime import date, timedelta


def show_detail(item_id):
    if st.button("← Kembali ke daftar", key="back"):
        st.session_state.pop("selected_item", None)
        st.rerun()
    item = item_service.get_item(item_id)
    if not item:
        st.error("Barang tidak ditemukan.")
        return
    user = auth_service.current_user()
    is_owner = bool(user and user["id"] == item["owner_id"])
    cat = item.get("categories") or {}
    owner = item.get("profiles") or {}
    left, right = st.columns([1, 1])
    with left:
        if item.get("image_url"):
            st.image(item["image_url"])
        else:
            st.markdown('<div class="cc-noimg">📦</div>', unsafe_allow_html=True)
    with right:
        st.markdown(badge(TYPE_LABELS[item["listing_type"]]) + badge(f"{cat.get('icon','')} {cat.get('name','')}", "muted")
                    + badge(CONDITION_LABELS[item["condition"]], "muted"), unsafe_allow_html=True)
        st.markdown(f"## {safe_html(item['title'])}")
        st.markdown(f'<div class="cc-price" style="font-size:1.4rem">{safe_html(price_label(item))}</div>',
                    unsafe_allow_html=True)
        st.caption(f"Pemilik: {owner.get('full_name', '-')}"
                   + (f" · {owner['faculty']}" if owner.get("faculty") else ""))
        st.markdown(f'<div class="cc-text">{safe_html(item["description"])}</div>', unsafe_allow_html=True)
        contact = item_service.get_contact(item_id)
        if contact:
            st.success(f"Kontak pemilik: {contact['contact']}")
        else:
            st.caption("🔒 Kontak pemilik akan terlihat setelah request kamu diterima.")

    st.divider()
    if item["status"] != "AVAILABLE":
        st.warning("Barang ini sedang tidak tersedia.")
    elif is_owner:
        st.info("Ini listing milikmu. Kelola di halaman Listing Saya.")
    elif not user:
        st.info("Masuk untuk mengajukan transaksi.")
        if st.button("Masuk / Daftar", key="det_login"):
            st.switch_page("pages/Login.py")
    else:
        st.subheader("Ajukan transaksi")
        options = {"SALE": ["BUY"], "RENT": ["RENT"], "BOTH": ["BUY", "RENT"], "LEND": ["BORROW"]}[item["listing_type"]]
        labels = {"BUY": f"Beli ({rupiah(item.get('sale_price'))})",
                  "RENT": f"Sewa ({rupiah(item.get('rent_price_per_day'))}/hari)", "BORROW": "Pinjam (gratis)"}
        rtype = st.radio("Jenis request", options, format_func=labels.get, horizontal=True, key="rq_type")
        start = due = None
        if rtype in ("RENT", "BORROW"):
            d1, d2 = st.columns(2)
            start = d1.date_input("Tanggal mulai", value=date.today(), min_value=date.today(), key="rq_start")
            due = d2.date_input("Jatuh tempo pengembalian", value=date.today() + timedelta(days=3),
                                min_value=date.today(), key="rq_due")
            if due >= start and rtype == "RENT":
                days = (due - start).days + 1
                st.caption(f"Estimasi biaya sewa: {rupiah(days * (item.get('rent_price_per_day') or 0))} ({days} hari)")
        contact_in = st.text_input("Kontak kamu (WA/Line/IG)*", key="rq_contact")
        msg = st.text_area("Pesan untuk pemilik (opsional)", max_chars=500, key="rq_msg")
        if st.button("Kirim request", type="primary", key="rq_submit"):
            errs = validate_request(rtype, start, due, contact_in)
            if errs:
                for e in errs:
                    st.error(e)
            else:
                try:
                    with st.spinner("Mengirim request…"):
                        request_service.create_request(item_id, user["id"], rtype, contact_in, msg, start, due)
                    st.success("Request terkirim! Pantau statusnya di halaman Request.")
                except ServiceError as e:
                    st.error(str(e))

    rel = item_service.related_items(item["category_id"], item_id)
    if rel:
        st.subheader("Barang serupa")
        item_grid(rel, key_prefix="rel")


st.title("🔎 Jelajahi Marketplace")
try:
    selected = st.session_state.get("selected_item")
    if selected:
        show_detail(selected)
    else:
        cats = item_service.get_categories()
        f = explore_filters(cats)
        with st.spinner("Memuat barang…"):
            items = item_service.list_items(**f)
        st.caption(f"{len(items)} barang ditemukan")
        if items:
            item_grid(items, key_prefix="ex")
        else:
            st.info("Tidak ada barang yang cocok. Coba ubah kata kunci atau filter.")
except ServiceError as e:
    st.error(str(e))
