"""Form listing yang dipakai bersama oleh Add Listing dan Edit (My Listings)."""
import streamlit as st

from utils.helpers import CONDITION_LABELS, TYPE_LABELS, process_image
from utils.validators import validate_listing, validate_photo


def listing_form(prefix: str, categories: list, item: dict = None, contact: dict = None,
                 submit_label: str = "Simpan"):
    """Return dict data (+ 'photo' bytes JPEG atau None) jika valid & disubmit, selain itu None."""
    item, contact = item or {}, contact or {}
    editing = bool(item)
    ids = [c["id"] for c in categories]
    names = {c["id"]: f"{c['icon']} {c['name']}" for c in categories}
    types = list(TYPE_LABELS)
    conds = list(CONDITION_LABELS)

    title = st.text_input("Nama barang*", value=item.get("title", ""), max_chars=120, key=f"{prefix}_title")
    desc = st.text_area("Deskripsi*", value=item.get("description", ""), key=f"{prefix}_desc",
                        help="Jelaskan spesifikasi, kelengkapan, dan alasan dijual/disewakan.")
    c1, c2 = st.columns(2)
    category_id = c1.selectbox("Kategori*", ids, format_func=names.get, key=f"{prefix}_cat",
                               index=ids.index(item["category_id"]) if item.get("category_id") in ids else 0)
    condition = c2.selectbox("Kondisi*", conds, format_func=CONDITION_LABELS.get, key=f"{prefix}_cond",
                             index=conds.index(item["condition"]) if item.get("condition") in conds else 2)
    listing_type = st.radio("Tipe transaksi*", types, format_func=TYPE_LABELS.get, horizontal=True,
                            key=f"{prefix}_type",
                            index=types.index(item["listing_type"]) if item.get("listing_type") in types else 0)
    sale = rent = None
    p1, p2 = st.columns(2)
    if listing_type in ("SALE", "BOTH"):
        sale = p1.number_input("Harga jual (Rp)*", min_value=0, step=1000, key=f"{prefix}_sale",
                               value=int(item.get("sale_price") or 0))
    if listing_type in ("RENT", "BOTH"):
        rent = p2.number_input("Tarif sewa per hari (Rp)*", min_value=0, step=500, key=f"{prefix}_rent",
                               value=int(item.get("rent_price_per_day") or 0))
    contact_txt = st.text_input("Kontak (WhatsApp / Line / IG)*", value=contact.get("contact", ""),
                                key=f"{prefix}_contact")
    contact_public = st.checkbox("Tampilkan kontak ke semua pengguna", value=bool(contact.get("is_public")),
                                 key=f"{prefix}_cpub",
                                 help="Jika tidak dicentang, kontak hanya terlihat oleh pengaju yang requestnya kamu terima.")
    status = "AVAILABLE"
    if editing:
        status = st.selectbox("Status listing", ["AVAILABLE", "UNLISTED"], key=f"{prefix}_status",
                              format_func=lambda s: "Tersedia" if s == "AVAILABLE" else "Sembunyikan",
                              index=0 if item.get("status") != "UNLISTED" else 1)
    up = st.file_uploader("Foto barang (JPG/PNG/WEBP, maks 3 MB)" + ("" if editing else "*"),
                          type=["jpg", "jpeg", "png", "webp"], key=f"{prefix}_photo")

    if st.button(submit_label, type="primary", key=f"{prefix}_submit"):
        errors = validate_listing(title, desc, category_id, condition, listing_type, sale, rent, contact_txt)
        photo = None
        if up is not None:
            raw = up.getvalue()
            errors += validate_photo(up.name, len(raw))
            if not errors:
                try:
                    photo = process_image(raw)
                except Exception:  # noqa: BLE001
                    errors.append("File foto tidak valid atau rusak.")
        elif not editing:
            errors.append("Foto barang wajib diunggah.")
        if errors:
            for e in errors:
                st.error(e)
            return None
        return {"title": title, "description": desc, "category_id": category_id, "condition": condition,
                "listing_type": listing_type, "sale_price": sale, "rent_price_per_day": rent,
                "contact": contact_txt, "contact_public": contact_public, "status": status, "photo": photo}
    return None
