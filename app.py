"""Entry point CampusCycle:  streamlit run app.py"""
import streamlit as st

st.set_page_config(page_title="CampusCycle", page_icon="♻️", layout="wide")

from components.navbar import render_sidebar  # noqa: E402
from components.style import inject_css  # noqa: E402

inject_css()
pages = [
    st.Page("pages/Home.py", title="Beranda", icon="🏠", default=True),
    st.Page("pages/Explore.py", title="Jelajahi", icon="🔎"),
    st.Page("pages/Add_Listing.py", title="Tambah Listing", icon="➕"),
    st.Page("pages/My_Listings.py", title="Listing Saya", icon="📦"),
    st.Page("pages/Requests.py", title="Request", icon="📨"),
    st.Page("pages/My_Borrowings.py", title="Peminjaman", icon="⏳"),
    st.Page("pages/Profile.py", title="Profil", icon="👤"),
    st.Page("pages/Login.py", title="Masuk / Daftar", icon="🔐"),
]
page = st.navigation(pages)
render_sidebar()
page.run()
