"""Konfigurasi aplikasi. Secret dibaca dari st.secrets (deployment) atau env var (lokal)."""
import os

APP_NAME = "CampusCycle"
BUCKET = "item-photos"
ALLOWED_PHOTO_EXT = ("jpg", "jpeg", "png", "webp")
MAX_PHOTO_BYTES = 3 * 1024 * 1024  # 3 MB
MIN_PASSWORD_LEN = 8

try:  # opsional, untuk development lokal
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


def get_secret(section: str, key: str):
    """Ambil secret dari Streamlit secrets; fallback ke env var SECTION_KEY."""
    try:
        import streamlit as st
        return st.secrets[section][key]
    except Exception:
        return os.getenv(f"{section}_{key}".upper())
