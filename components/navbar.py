import streamlit as st

from services import auth_service


def render_sidebar():
    with st.sidebar:
        st.markdown("## ♻️ CampusCycle")
        st.caption("Marketplace jual, sewa & pinjam antarmahasiswa")
        st.divider()
        if auth_service.is_logged_in():
            prof = auth_service.get_profile() or {}
            st.markdown(f"**{prof.get('full_name', 'Pengguna')}**")
            st.caption(auth_service.current_user()["email"])
            if st.button("Keluar", key="sb_logout"):
                auth_service.sign_out()
                st.rerun()
        else:
            st.info("Kamu belum masuk.")
            if st.button("Masuk / Daftar", type="primary", key="sb_login"):
                st.switch_page("pages/Login.py")
