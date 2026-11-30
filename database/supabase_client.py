"""Satu client Supabase per sesi browser (menyimpan JWT user sehingga RLS berlaku)."""
import base64
import json

import streamlit as st
from supabase import create_client, Client

from config import get_secret


class ServiceError(Exception):
    """Error dengan pesan yang aman & informatif untuk ditampilkan ke user."""


def _jwt_role(token: str):
    try:
        payload = token.split(".")[1]
        payload += "=" * (-len(payload) % 4)
        return json.loads(base64.urlsafe_b64decode(payload)).get("role")
    except Exception:
        return None


def get_client() -> Client:
    if "sb_client" not in st.session_state:
        url = get_secret("supabase", "url")
        key = get_secret("supabase", "anon_key")
        if not url or not key:
            st.error("Konfigurasi Supabase belum diatur. Isi `url` dan `anon_key` di Streamlit secrets "
                     "(lihat README).")
            st.stop()
        if _jwt_role(key) == "service_role":
            st.error("Terdeteksi service_role key. Demi keamanan, gunakan anon/publishable key saja.")
            st.stop()
        st.session_state["sb_client"] = create_client(url, key)
    return st.session_state["sb_client"]


def friendly_error(e: Exception) -> str:
    msg = str(getattr(e, "message", None) or e)
    low = msg.lower()
    if "uq_requests_one_pending_per_user_item" in low:
        return "Kamu sudah punya request yang masih menunggu untuk barang ini."
    if "uq_requests_one_accepted_per_item" in low:
        return "Barang ini sudah memiliki transaksi aktif."
    if "row-level security" in low or "permission denied" in low:
        return "Kamu tidak memiliki izin untuk melakukan aksi ini."
    if "invalid login credentials" in low:
        return "Email atau password salah."
    if "already registered" in low:
        return "Email ini sudah terdaftar. Silakan masuk."
    if "email not confirmed" in low:
        return "Email belum dikonfirmasi. Cek inbox kamu."
    if "rate limit" in low:
        return "Terlalu banyak percobaan. Coba lagi beberapa saat."
    if "failed to fetch" in low or "connection" in low or "timed out" in low:
        return "Tidak dapat terhubung ke server. Periksa koneksi internet kamu."
    return msg


def call(fn):
    """Jalankan operasi Supabase; ubah semua exception menjadi ServiceError."""
    try:
        return fn()
    except ServiceError:
        raise
    except Exception as e:  # noqa: BLE001
        raise ServiceError(friendly_error(e)) from e
