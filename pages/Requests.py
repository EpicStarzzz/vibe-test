import streamlit as st

from components.style import badge
from database.supabase_client import ServiceError
from services import auth_service, item_service, request_service
from utils.helpers import REQUEST_STATUS_LABELS, REQUEST_TYPE_LABELS, safe_html

user = auth_service.require_login()
st.title("📨 Request Transaksi")
if msg := st.session_state.pop("rq_flash", None):
    st.success(msg)

KIND = {"PENDING": "warn", "ACCEPTED": "ok", "COMPLETED": "ok", "REJECTED": "bad", "CANCELLED": "muted"}


def run(fn, *args, flash):
    try:
        fn(*args)
        st.session_state["rq_flash"] = flash
        st.rerun()
    except ServiceError as e:
        st.error(str(e))


def header(r):
    it = r.get("items") or {}
    st.markdown(f'<div class="cc-title">{safe_html(it.get("title", "(barang dihapus)"))}</div>', unsafe_allow_html=True)
    st.markdown(badge(REQUEST_TYPE_LABELS[r["request_type"]]) + badge(REQUEST_STATUS_LABELS[r["status"]], KIND[r["status"]]),
                unsafe_allow_html=True)
    if r.get("start_date"):
        st.caption(f"Periode: {r['start_date']} → {r['due_date']}")


try:
    tab_in, tab_out = st.tabs(["Masuk (barang saya)", "Request saya"])
    with tab_in:
        rows = request_service.incoming_requests(user["id"])
        if not rows:
            st.info("Belum ada request masuk.")
        for r in rows:
            with st.container(border=True):
                header(r)
                st.caption(f"Dari: {(r.get('profiles') or {}).get('full_name', '-')} · Kontak: {r['requester_contact']}")
                if r.get("message"):
                    st.markdown(f'<div class="cc-text">{safe_html(r["message"])}</div>', unsafe_allow_html=True)
                c1, c2, _ = st.columns([1, 1, 4])
                if r["status"] == "PENDING":
                    if c1.button("Terima", type="primary", key=f"acc_{r['id']}"):
                        run(request_service.respond, r["id"], True, flash="Request diterima.")
                    if c2.button("Tolak", key=f"rej_{r['id']}"):
                        run(request_service.respond, r["id"], False, flash="Request ditolak.")
                elif r["status"] == "ACCEPTED" and r["request_type"] == "BUY":
                    if c1.button("Selesaikan penjualan", type="primary", key=f"done_{r['id']}"):
                        run(request_service.complete_sale, r["id"], flash="Penjualan selesai.")
                    if c2.button("Batalkan reservasi", key=f"unres_{r['id']}"):
                        run(request_service.cancel_accepted_sale, r["id"], flash="Reservasi dibatalkan.")
                elif r["status"] == "ACCEPTED":
                    st.caption("Pantau pengembalian di halaman Peminjaman.")
    with tab_out:
        rows = request_service.my_requests(user["id"])
        if not rows:
            st.info("Kamu belum mengajukan request. Jelajahi marketplace untuk memulai.")
        for r in rows:
            with st.container(border=True):
                header(r)
                st.caption(f"Pemilik: {((r.get('items') or {}).get('profiles') or {}).get('full_name', '-')}")
                if r["status"] == "PENDING":
                    if st.button("Batalkan request", key=f"can_{r['id']}"):
                        run(request_service.cancel, r["id"], flash="Request dibatalkan.")
                elif r["status"] in ("ACCEPTED", "COMPLETED"):
                    c = item_service.get_contact((r.get("items") or {}).get("id"))
                    if c:
                        st.success(f"Kontak pemilik: {c['contact']}")
except ServiceError as e:
    st.error(str(e))
