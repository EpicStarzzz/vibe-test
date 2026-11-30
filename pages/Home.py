import streamlit as st

from components.item_card import item_grid
from database.supabase_client import ServiceError
from services import item_service

st.markdown('<div class="cc-hero"><h1>♻️ CampusCycle</h1>'
            '<p>Beli, sewa, dan pinjam barang antarmahasiswa — satu tempat, tercatat rapi.</p></div>',
            unsafe_allow_html=True)

q = st.text_input("Cari", placeholder="Cari barang: diktat, kalkulator, kipas…", label_visibility="collapsed",
                  key="home_q")
if st.button("Cari di Marketplace", type="primary", key="home_go"):
    st.session_state["pending_filter"] = {"search": q}
    st.session_state.pop("selected_item", None)
    st.switch_page("pages/Explore.py")

try:
    cats = item_service.get_categories()
    st.subheader("Kategori")
    cols = st.columns(max(len(cats), 1))
    for col, c in zip(cols, cats):
        if col.button(f"{c['icon']}\n{c['name']}", key=f"home_cat_{c['id']}"):
            st.session_state["pending_filter"] = {"category_id": c["id"]}
            st.session_state.pop("selected_item", None)
            st.switch_page("pages/Explore.py")

    st.subheader("Barang terbaru")
    with st.spinner("Memuat barang…"):
        items = item_service.list_items(limit=6)
    if items:
        item_grid(items, key_prefix="home")
    else:
        st.info("Belum ada listing. Jadilah yang pertama menawarkan barang!")
        if st.button("Tambah listing", key="home_add"):
            st.switch_page("pages/Add_Listing.py")
except ServiceError as e:
    st.error(str(e))
