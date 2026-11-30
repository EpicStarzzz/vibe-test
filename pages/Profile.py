import streamlit as st

from database.supabase_client import ServiceError
from services import auth_service

user = auth_service.require_login()
st.title("👤 Profil")
try:
    prof = auth_service.get_profile() or {}
    st.caption(f"Email: {user['email']}")
    name = st.text_input("Nama lengkap", value=prof.get("full_name", ""), max_chars=100, key="pf_name")
    fac = st.text_input("Fakultas / jurusan", value=prof.get("faculty") or "", max_chars=100, key="pf_fac")
    bio = st.text_area("Bio singkat", value=prof.get("bio") or "", max_chars=500, key="pf_bio")
    if st.button("Simpan profil", type="primary", key="pf_save"):
        if not name.strip():
            st.error("Nama tidak boleh kosong.")
        else:
            auth_service.update_profile(user["id"], name, fac, bio)
            st.success("Profil diperbarui.")
except ServiceError as e:
    st.error(str(e))
