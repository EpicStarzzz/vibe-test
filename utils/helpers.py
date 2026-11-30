"""Fungsi bantu murni: format, label, pemrosesan gambar, status peminjaman."""
import html
import io
from datetime import date

from PIL import Image, ImageOps

CONDITION_LABELS = {"NEW": "Baru", "LIKE_NEW": "Seperti baru", "GOOD": "Baik", "FAIR": "Cukup"}
TYPE_LABELS = {"SALE": "Dijual", "RENT": "Disewakan", "BOTH": "Jual & Sewa", "LEND": "Dipinjamkan"}
REQUEST_TYPE_LABELS = {"BUY": "Beli", "RENT": "Sewa", "BORROW": "Pinjam"}
REQUEST_STATUS_LABELS = {"PENDING": "Menunggu", "ACCEPTED": "Diterima", "REJECTED": "Ditolak",
                         "CANCELLED": "Dibatalkan", "COMPLETED": "Selesai"}
ITEM_STATUS_LABELS = {"AVAILABLE": "Tersedia", "RESERVED": "Dipesan", "ON_LOAN": "Sedang dipinjam/disewa",
                      "SOLD": "Terjual", "UNLISTED": "Disembunyikan"}
BORROW_STATUS_LABELS = {"ONGOING": "Berlangsung", "OVERDUE": "Terlambat", "RETURNED": "Dikembalikan"}


def rupiah(n) -> str:
    return "Rp" + f"{int(n or 0):,}".replace(",", ".")


def price_label(item: dict) -> str:
    t = item.get("listing_type")
    sale, rent = item.get("sale_price"), item.get("rent_price_per_day")
    if t == "SALE":
        return rupiah(sale)
    if t == "RENT":
        return f"{rupiah(rent)}/hari"
    if t == "BOTH":
        return f"{rupiah(sale)} · {rupiah(rent)}/hari"
    return "Gratis (pinjam)"


def safe_html(text) -> str:
    """Escape teks buatan user sebelum dimasukkan ke HTML."""
    return html.escape(str(text or ""))


def process_image(data: bytes, max_side: int = 1200) -> bytes:
    """Validasi bahwa data benar-benar gambar, perbaiki orientasi, kecilkan, simpan sebagai JPEG."""
    probe = Image.open(io.BytesIO(data))
    probe.verify()
    img = ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert("RGB")
    img.thumbnail((max_side, max_side))
    out = io.BytesIO()
    img.save(out, "JPEG", quality=85, optimize=True)
    return out.getvalue()


def to_date(v):
    if v is None or isinstance(v, date):
        return v
    return date.fromisoformat(str(v)[:10])


def effective_borrow_status(b: dict, today=None) -> str:
    """Status tampilan: RETURNED > OVERDUE (lewat jatuh tempo) > ONGOING."""
    today = today or date.today()
    if b.get("returned_at") or b.get("status") == "RETURNED":
        return "RETURNED"
    due = to_date(b.get("due_date"))
    if due and due < today:
        return "OVERDUE"
    return "ONGOING"


def days_left(due, today=None) -> int:
    today = today or date.today()
    return (to_date(due) - today).days
