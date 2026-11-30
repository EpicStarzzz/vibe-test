import streamlit as st

from components.style import badge
from database.supabase_client import ServiceError
from services import auth_service, borrowing_service
from utils.helpers import BORROW_STATUS_LABELS, days_left, effective_borrow_status, safe_html

user = auth_service.require_login()
st.title("⏳ Peminjaman & Penyewaan")
if msg := st.session_state.pop("bw_flash", None):
    st.success(msg)

KIND = {"ONGOING": "ok", "OVERDUE": "bad", "RETURNED": "muted"}


def render(rows, as_owner: bool):
    if not rows:
        st.info("Belum ada data.")
        return
    active = [b for b in rows if effective_borrow_status(b) != "RETURNED"]
    done = [b for b in rows if effective_borrow_status(b) == "RETURNED"]
    for group, title in ((active, "Aktif"), (done, "Riwayat")):
        if not group:
            continue
        st.subheader(title)
        for b in group:
            status = effective_borrow_status(b)
            other = (b["borrower"] if as_owner else b["owner"]) or {}
            with st.container(border=True):
                c1, c2 = st.columns([1, 4])
                with c1:
                    if (b.get("items") or {}).get("image_url"):
                        st.image(b["items"]["image_url"])
                with c2:
                    st.markdown(f'<div class="cc-title">{safe_html((b.get("items") or {}).get("title", "-"))}</div>',
                                unsafe_allow_html=True)
                    st.markdown(badge(BORROW_STATUS_LABELS[status], KIND[status]), unsafe_allow_html=True)
                    st.caption(("Dipinjam oleh " if as_owner else "Pemilik: ") + other.get("full_name", "-")
                               + f" · {b['start_date']} → {b['due_date']}")
                    if status == "ONGOING":
                        st.caption(f"Sisa {days_left(b['due_date'])} hari")
                    elif status == "OVERDUE":
                        st.error(f"Terlambat {-days_left(b['due_date'])} hari")
                    if as_owner and status != "RETURNED":
                        if st.button("Konfirmasi dikembalikan", type="primary", key=f"ret_{b['id']}"):
                            try:
                                borrowing_service.confirm_return(b["id"])
                                st.session_state["bw_flash"] = "Pengembalian dikonfirmasi."
                                st.rerun()
                            except ServiceError as e:
                                st.error(str(e))


try:
    borrowing_service.refresh_overdue()
    t1, t2 = st.tabs(["Saya pinjam/sewa", "Barang saya dipinjam"])
    with t1:
        render(borrowing_service.borrowed_by(user["id"]), as_owner=False)
    with t2:
        render(borrowing_service.lent_by(user["id"]), as_owner=True)
except ServiceError as e:
    st.error(str(e))
