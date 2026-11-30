import streamlit as st

from database.supabase_client import get_client, call, ServiceError


def current_user():
    return st.session_state.get("user")


def is_logged_in() -> bool:
    return current_user() is not None


def require_login():
    """Hentikan render halaman jika belum login."""
    if not is_logged_in():
        st.warning("Silakan masuk terlebih dahulu untuk mengakses halaman ini.")
        if st.button("Ke halaman Masuk", type="primary"):
            st.switch_page("pages/Login.py")
        st.stop()
    return current_user()


def _set_user(user):
    st.session_state["user"] = {"id": user.id, "email": user.email}
    st.session_state.pop("profile", None)


def sign_up(email, password, full_name) -> bool:
    """Return True jika langsung login; False jika perlu konfirmasi email."""
    sb = get_client()
    res = call(lambda: sb.auth.sign_up({"email": email.strip(), "password": password,
                                        "options": {"data": {"full_name": full_name.strip()}}}))
    if res.session is not None and res.user is not None:
        _set_user(res.user)
        return True
    return False


def sign_in(email, password):
    sb = get_client()
    res = call(lambda: sb.auth.sign_in_with_password({"email": email.strip(), "password": password}))
    if res.user is None:
        raise ServiceError("Login gagal.")
    _set_user(res.user)


def sign_out():
    sb = st.session_state.get("sb_client")
    if sb is not None:
        try:
            sb.auth.sign_out()
        except Exception:  # noqa: BLE001
            pass
    for k in list(st.session_state.keys()):
        del st.session_state[k]


def get_profile(uid=None):
    uid = uid or (current_user() or {}).get("id")
    if not uid:
        return None
    cached = st.session_state.get("profile")
    if cached and cached.get("id") == uid:
        return cached
    sb = get_client()
    res = call(lambda: sb.table("profiles").select("*").eq("id", uid).limit(1).execute())
    prof = res.data[0] if res.data else None
    if prof and uid == (current_user() or {}).get("id"):
        st.session_state["profile"] = prof
    return prof


def update_profile(uid, full_name, faculty, bio):
    sb = get_client()
    data = {"full_name": full_name.strip(), "faculty": (faculty or "").strip() or None,
            "bio": (bio or "").strip() or None}
    res = call(lambda: sb.table("profiles").update(data).eq("id", uid).execute())
    if not res.data:
        raise ServiceError("Profil tidak dapat diperbarui.")
    st.session_state.pop("profile", None)
