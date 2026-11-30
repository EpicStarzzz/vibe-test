import streamlit as st

from components.style import badge
from utils.helpers import TYPE_LABELS, price_label, safe_html


def open_item(item_id):
    st.session_state["selected_item"] = item_id


def item_card(item: dict, key_prefix: str = "card"):
    cat = (item.get("categories") or {})
    owner = (item.get("profiles") or {}).get("full_name", "-")
    with st.container(border=True):
        if item.get("image_url"):
            st.image(item["image_url"])
        else:
            st.markdown('<div class="cc-noimg">📦</div>', unsafe_allow_html=True)
        st.markdown(badge(TYPE_LABELS.get(item["listing_type"], ""))
                    + badge(f"{cat.get('icon', '')} {cat.get('name', '')}".strip(), "muted"),
                    unsafe_allow_html=True)
        st.markdown(f'<div class="cc-title">{safe_html(item["title"])}</div>'
                    f'<div class="cc-price">{safe_html(price_label(item))}</div>'
                    f'<div class="cc-meta">oleh {safe_html(owner)}</div>', unsafe_allow_html=True)
        if st.button("Lihat detail", key=f"{key_prefix}_{item['id']}", on_click=open_item, args=(item["id"],)):
            st.switch_page("pages/Explore.py")


def item_grid(items: list, cols: int = 3, key_prefix: str = "grid"):
    for i in range(0, len(items), cols):
        row = st.columns(cols)
        for col, item in zip(row, items[i:i + cols]):
            with col:
                item_card(item, key_prefix)
