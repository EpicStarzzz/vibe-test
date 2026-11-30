import uuid

from config import BUCKET
from database.supabase_client import get_client, call, ServiceError

ITEM_SELECT = "*, categories(name,icon), profiles(full_name,faculty)"


def _clean_search(q: str) -> str:
    # buang karakter yang punya arti khusus di filter PostgREST / ilike
    return "".join(ch for ch in (q or "") if ch not in "%,()*\\").strip()


def get_categories():
    sb = get_client()
    return call(lambda: sb.table("categories").select("*").order("sort_order").execute()).data or []


def list_items(search="", category_id=None, tx_filter="ALL", sort="newest", owner_id=None, limit=60):
    """tx_filter: ALL | BUY | RENT | BORROW. owner_id=None -> hanya barang AVAILABLE."""
    sb = get_client()
    q = sb.table("items").select(ITEM_SELECT)
    if owner_id:
        q = q.eq("owner_id", owner_id)
    else:
        q = q.eq("status", "AVAILABLE")
    s = _clean_search(search)
    if s:
        q = q.ilike("title", f"%{s}%")
    if category_id:
        q = q.eq("category_id", category_id)
    if tx_filter == "BUY":
        q = q.in_("listing_type", ["SALE", "BOTH"])
    elif tx_filter == "RENT":
        q = q.in_("listing_type", ["RENT", "BOTH"])
    elif tx_filter == "BORROW":
        q = q.eq("listing_type", "LEND")
    q = q.order("display_price") if sort == "cheapest" else q.order("created_at", desc=True)
    return call(lambda: q.limit(limit).execute()).data or []


def get_item(item_id):
    sb = get_client()
    res = call(lambda: sb.table("items").select(ITEM_SELECT).eq("id", item_id).limit(1).execute())
    return res.data[0] if res.data else None


def get_contact(item_id):
    """Return baris item_contacts jika boleh dilihat user (RLS), selain itu None."""
    sb = get_client()
    res = call(lambda: sb.table("item_contacts").select("*").eq("item_id", item_id).limit(1).execute())
    return res.data[0] if res.data else None


def _upload_photo(owner_id, jpeg_bytes):
    sb = get_client()
    path = f"{owner_id}/{uuid.uuid4().hex}.jpg"
    call(lambda: sb.storage.from_(BUCKET).upload(path, jpeg_bytes, {"content-type": "image/jpeg"}))
    return path, sb.storage.from_(BUCKET).get_public_url(path)


def _remove_photo(path):
    if not path:
        return
    try:
        get_client().storage.from_(BUCKET).remove([path])
    except Exception:  # noqa: BLE001 - gagal hapus file tidak boleh menggagalkan alur utama
        pass


def create_item(owner_id, d: dict, photo_jpeg=None):
    sb = get_client()
    path = url = None
    if photo_jpeg:
        path, url = _upload_photo(owner_id, photo_jpeg)
    row = {"owner_id": owner_id, "category_id": d["category_id"], "title": d["title"].strip(),
           "description": d["description"].strip(), "condition": d["condition"],
           "listing_type": d["listing_type"], "sale_price": d.get("sale_price"),
           "rent_price_per_day": d.get("rent_price_per_day"), "image_url": url, "image_path": path}
    try:
        res = call(lambda: sb.table("items").insert(row).execute())
        item_id = res.data[0]["id"]
        call(lambda: sb.table("item_contacts").insert(
            {"item_id": item_id, "contact": d["contact"].strip(), "is_public": d["contact_public"]}).execute())
    except ServiceError:
        _remove_photo(path)  # rollback foto jika insert gagal
        raise
    return item_id


def update_item(owner_id, item_id, d: dict, new_photo_jpeg=None):
    sb = get_client()
    existing = get_item(item_id)
    if not existing or existing["owner_id"] != owner_id:
        raise ServiceError("Kamu hanya dapat mengedit listing milikmu sendiri.")
    patch = {"category_id": d["category_id"], "title": d["title"].strip(),
             "description": d["description"].strip(), "condition": d["condition"],
             "listing_type": d["listing_type"], "sale_price": d.get("sale_price"),
             "rent_price_per_day": d.get("rent_price_per_day"), "status": d["status"]}
    new_path = None
    if new_photo_jpeg:
        new_path, new_url = _upload_photo(owner_id, new_photo_jpeg)
        patch.update(image_url=new_url, image_path=new_path)
    try:
        res = call(lambda: sb.table("items").update(patch).eq("id", item_id).eq("owner_id", owner_id).execute())
        if not res.data:
            raise ServiceError("Listing tidak dapat diubah (mungkin sedang dalam transaksi).")
        call(lambda: sb.table("item_contacts").upsert(
            {"item_id": item_id, "contact": d["contact"].strip(), "is_public": d["contact_public"]}).execute())
    except ServiceError:
        _remove_photo(new_path)
        raise
    if new_photo_jpeg:
        _remove_photo(existing.get("image_path"))


def delete_item(owner_id, item_id):
    sb = get_client()
    existing = get_item(item_id)
    if not existing or existing["owner_id"] != owner_id:
        raise ServiceError("Kamu hanya dapat menghapus listing milikmu sendiri.")
    res = call(lambda: sb.table("items").delete().eq("id", item_id).eq("owner_id", owner_id).execute())
    if not res.data:
        raise ServiceError("Listing tidak dapat dihapus (mungkin sedang dalam transaksi).")
    _remove_photo(existing.get("image_path"))


def related_items(category_id, exclude_id, limit=3):
    sb = get_client()
    q = (sb.table("items").select(ITEM_SELECT).eq("status", "AVAILABLE").eq("category_id", category_id)
         .neq("id", exclude_id).order("created_at", desc=True).limit(limit))
    return call(lambda: q.execute()).data or []
