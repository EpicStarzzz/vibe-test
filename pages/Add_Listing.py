import streamlit as st

from components.listing_form import listing_form
from database.supabase_client import ServiceError
from services import auth_service, item_service

user = auth_service.require_login()
st.title("➕ Tambah Listing")
if st.session_state.pop("listing_created", False):
    st.success("Listing berhasil dibuat dan sudah tampil di Jelajahi!")

try:
    cats = item_service.get_categories()
    if not cats:
        st.error("Kategori belum tersedia. Jalankan sql/03_seed.sql di Supabase.")
        st.stop()
    nonce = st.session_state.setdefault("add_nonce", 0)
    data = listing_form(f"add{nonce}", cats, submit_label="Terbitkan listing")
    if data:
        with st.spinner("Menyimpan listing…"):
            item_service.create_item(user["id"], data, data.pop("photo"))
        st.session_state["add_nonce"] = nonce + 1  # reset form
        st.session_state["listing_created"] = True
        st.rerun()
except ServiceError as e:
    st.error(str(e))
