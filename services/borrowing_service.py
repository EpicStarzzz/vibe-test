from database.supabase_client import get_client, call

B_SELECT = ("*, items(title,image_url), "
            "owner:profiles!borrowings_owner_id_fkey(full_name), "
            "borrower:profiles!borrowings_borrower_id_fkey(full_name)")


def refresh_overdue():
    sb = get_client()
    call(lambda: sb.rpc("refresh_overdue").execute())


def borrowed_by(uid):
    """Barang yang saya pinjam/sewa."""
    sb = get_client()
    q = sb.table("borrowings").select(B_SELECT).eq("borrower_id", uid).order("due_date")
    return call(lambda: q.execute()).data or []


def lent_by(uid):
    """Barang saya yang dipinjam/disewa orang lain."""
    sb = get_client()
    q = sb.table("borrowings").select(B_SELECT).eq("owner_id", uid).order("due_date")
    return call(lambda: q.execute()).data or []


def confirm_return(borrowing_id):
    sb = get_client()
    call(lambda: sb.rpc("confirm_return", {"p_borrowing_id": borrowing_id}).execute())
