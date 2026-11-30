"""Validasi input murni (tanpa dependensi Streamlit/Supabase) agar mudah dites."""
import re
from datetime import date

from config import ALLOWED_PHOTO_EXT, MAX_PHOTO_BYTES, MIN_PASSWORD_LEN

LISTING_TYPES = ("SALE", "RENT", "BOTH", "LEND")
CONDITIONS = ("NEW", "LIKE_NEW", "GOOD", "FAIR")
REQUEST_TYPES = ("BUY", "RENT", "BORROW")
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_photo(filename: str, size: int) -> list:
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    errors = []
    if ext not in ALLOWED_PHOTO_EXT:
        errors.append(f"Format foto harus {', '.join(ALLOWED_PHOTO_EXT)}.")
    if size > MAX_PHOTO_BYTES:
        errors.append(f"Ukuran foto maksimal {MAX_PHOTO_BYTES // (1024 * 1024)} MB.")
    if size <= 0:
        errors.append("File foto kosong.")
    return errors


def validate_listing(title, description, category_id, condition, listing_type,
                     sale_price, rent_price, contact) -> list:
    errors = []
    if not (title or "").strip():
        errors.append("Nama barang wajib diisi.")
    elif len(title.strip()) > 120:
        errors.append("Nama barang maksimal 120 karakter.")
    if not (description or "").strip():
        errors.append("Deskripsi tidak boleh kosong.")
    if category_id is None:
        errors.append("Kategori wajib dipilih.")
    if condition not in CONDITIONS:
        errors.append("Kondisi barang tidak valid.")
    if listing_type not in LISTING_TYPES:
        errors.append("Tipe transaksi tidak valid.")
    if listing_type in ("SALE", "BOTH"):
        if sale_price is None or sale_price <= 0:
            errors.append("Harga jual harus lebih dari 0.")
    if listing_type in ("RENT", "BOTH"):
        if rent_price is None or rent_price <= 0:
            errors.append("Tarif sewa per hari harus lebih dari 0.")
    for label, v in (("Harga jual", sale_price), ("Tarif sewa", rent_price)):
        if v is not None and v < 0:
            errors.append(f"{label} tidak boleh negatif.")
    if not (contact or "").strip():
        errors.append("Kontak wajib diisi.")
    return errors


def validate_email(email: str) -> bool:
    return bool(_EMAIL_RE.match((email or "").strip()))


def validate_register(email, password, full_name) -> list:
    errors = []
    if not validate_email(email):
        errors.append("Format email tidak valid.")
    if len(password or "") < MIN_PASSWORD_LEN:
        errors.append(f"Password minimal {MIN_PASSWORD_LEN} karakter.")
    if not (full_name or "").strip():
        errors.append("Nama lengkap wajib diisi.")
    return errors


def validate_request(request_type, start, due, contact, today=None) -> list:
    today = today or date.today()
    errors = []
    if request_type not in REQUEST_TYPES:
        errors.append("Tipe request tidak valid.")
    if not (contact or "").strip():
        errors.append("Kontak kamu wajib diisi agar pemilik bisa menghubungi.")
    if request_type in ("RENT", "BORROW"):
        if start is None or due is None:
            errors.append("Tanggal mulai dan jatuh tempo wajib diisi.")
        else:
            if start < today:
                errors.append("Tanggal mulai tidak boleh di masa lalu.")
            if due < start:
                errors.append("Jatuh tempo tidak boleh sebelum tanggal mulai.")
    return errors
