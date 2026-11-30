import streamlit as st

from components.listing_form import listing_form
from components.style import badge
from database.supabase_client import ServiceError
from services import auth_service, item_service
from utils.helpers import ITEM_STATUS_LABELS, TYPE_LABELS, price_label, safe_html

user = auth_service.require_login()
st.title("📦 Listing Saya")
if msg := st.session_state.pop("ml_flash", None):
    st.success(msg)

try:
    cats = item_service.get_categories()
    items = item_service.list_items(owner_id=user["id"], limit=200)
    if not items:
        st.info("Kamu belum punya listing.")
        if st.button("Buat listing pertama", type="primary"):
            st.switch_page("pages/Add_Listing.py")
    for it in items:
        editable = it["status"] in ("AVAILABLE", "UNLISTED")
        kind = {"AVAILABLE": "ok", "UNLISTED": "muted"}.get(it["status"], "warn")
        with st.container(border=True):
            c1, c2 = st.columns([1, 4])
            with c1:
                if it.get("image_url"):
                    st.image(it["image_url"])
            with c2:
                st.markdown(f'<div class="cc-title">{safe_html(it["title"])}</div>', unsafe_allow_html=True)
                st.markdown(badge(ITEM_STATUS_LABELS[it["status"]], kind) + badge(TYPE_LABELS[it["listing_type"]])
                            + badge(price_label(it), "muted"), unsafe_allow_html=True)
            if not editable:
                st.caption("Listing sedang dalam transaksi, jadi tidak dapat diubah/dihapus. "
                           "Selesaikan di halaman Request atau Peminjaman.")
                continue
            with st.expander("Edit / Hapus"):
                contact = item_service.get_contact(it["id"])
                data = listing_form(f"edit_{it['id']}", cats, item=it, contact=contact, submit_label="Simpan perubahan")
                if data:
                    try:
                        item_service.update_item(user["id"], it["id"], data, data.pop("photo"))
                        st.session_state["ml_flash"] = "Perubahan disimpan."
                        st.rerun()
                    except ServiceError as e:
                        st.error(str(e))
                st.divider()
                ok = st.checkbox("Saya yakin ingin menghapus listing ini", key=f"delchk_{it['id']}")
                if st.button("Hapus listing", key=f"del_{it['id']}", disabled=not ok):
                    try:
                        item_service.delete_item(user["id"], it["id"])
                        st.session_state["ml_flash"] = "Listing dihapus."
                        st.rerun()
                    except ServiceError as e:
                        st.error(str(e))
except ServiceError as e:
    st.error(str(e))
