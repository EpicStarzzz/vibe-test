import streamlit as st

TX_OPTIONS = {"ALL": "Semua", "BUY": "Beli", "RENT": "Sewa", "BORROW": "Pinjam"}
SORT_OPTIONS = {"newest": "Terbaru", "cheapest": "Harga terendah"}


def explore_filters(categories: list) -> dict:
    # Terapkan filter yang dikirim dari Beranda sebelum widget dibuat.
    pending = st.session_state.pop("pending_filter", None)
    if pending:
        st.session_state["ex_search"] = pending.get("search", "")
        st.session_state["ex_cat"] = pending.get("category_id")
        st.session_state["ex_tx"] = pending.get("tx", "ALL")
    cat_ids = [None] + [c["id"] for c in categories]
    cat_names = {None: "Semua kategori", **{c["id"]: f"{c['icon']} {c['name']}" for c in categories}}
    c1, c2, c3, c4 = st.columns([3, 2, 2, 2])
    search = c1.text_input("Cari barang", placeholder="Cari nama barang…", key="ex_search",
                           label_visibility="collapsed")
    cat = c2.selectbox("Kategori", cat_ids, format_func=cat_names.get, key="ex_cat",
                       label_visibility="collapsed")
    tx = c3.selectbox("Tipe", list(TX_OPTIONS), format_func=TX_OPTIONS.get, key="ex_tx",
                      label_visibility="collapsed")
    sort = c4.selectbox("Urutkan", list(SORT_OPTIONS), format_func=SORT_OPTIONS.get, key="ex_sort",
                        label_visibility="collapsed")
    return {"search": search, "category_id": cat, "tx_filter": tx, "sort": sort}
