from database.supabase_client import get_client, call, ServiceError

REQ_SELECT = ("*, items(id,title,image_url,owner_id,listing_type,status,sale_price,rent_price_per_day,"
              "profiles(full_name)), profiles(full_name)")


def create_request(item_id, requester_id, request_type, contact, message=None, start=None, due=None):
    sb = get_client()
    row = {"item_id": item_id, "requester_id": requester_id, "request_type": request_type,
           "requester_contact": contact.strip(), "message": (message or "").strip() or None,
           "start_date": start.isoformat() if start else None,
           "due_date": due.isoformat() if due else None}
    call(lambda: sb.table("requests").insert(row).execute())


def my_requests(uid):
    sb = get_client()
    q = sb.table("requests").select(REQ_SELECT).eq("requester_id", uid).order("created_at", desc=True)
    return call(lambda: q.execute()).data or []


def incoming_requests(uid):
    sb = get_client()
    q = (sb.table("requests").select(REQ_SELECT.replace("items(", "items!inner(", 1))
         .eq("items.owner_id", uid).order("created_at", desc=True))
    return call(lambda: q.execute()).data or []


def respond(request_id, accept: bool):
    sb = get_client()
    call(lambda: sb.rpc("respond_request", {"p_request_id": request_id, "p_accept": accept}).execute())


def cancel(request_id):
    sb = get_client()
    call(lambda: sb.rpc("cancel_request", {"p_request_id": request_id}).execute())


def complete_sale(request_id):
    sb = get_client()
    call(lambda: sb.rpc("complete_sale", {"p_request_id": request_id}).execute())


def cancel_accepted_sale(request_id):
    sb = get_client()
    call(lambda: sb.rpc("cancel_accepted_sale", {"p_request_id": request_id}).execute())
