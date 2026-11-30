import streamlit as st

from database.supabase_client import ServiceError
from services import auth_service
from utils.validators import validate_register

st.title("Masuk ke CampusCycle")
if auth_service.is_logged_in():
    st.success("Kamu sudah masuk.")
    if st.button("Jelajahi barang", type="primary"):
        st.switch_page("pages/Explore.py")
    st.stop()

tab_in, tab_up = st.tabs(["Masuk", "Daftar"])
with tab_in:
    email = st.text_input("Email", key="li_email")
    pw = st.text_input("Password", type="password", key="li_pw")
    if st.button("Masuk", type="primary", key="li_btn"):
        if not email or not pw:
            st.error("Email dan password wajib diisi.")
        else:
            try:
                with st.spinner("Memproses…"):
                    auth_service.sign_in(email, pw)
                st.rerun()
            except ServiceError as e:
                st.error(str(e))
with tab_up:
    name = st.text_input("Nama lengkap", key="su_name")
    email2 = st.text_input("Email", key="su_email")
    pw2 = st.text_input("Password (min. 8 karakter)", type="password", key="su_pw")
    if st.button("Daftar", type="primary", key="su_btn"):
        errs = validate_register(email2, pw2, name)
        if errs:
            for e in errs:
                st.error(e)
        else:
            try:
                with st.spinner("Membuat akun…"):
                    logged_in = auth_service.sign_up(email2, pw2, name)
                if logged_in:
                    st.rerun()
                else:
                    st.success("Akun dibuat. Cek email untuk konfirmasi, lalu masuk.")
            except ServiceError as e:
                st.error(str(e))
