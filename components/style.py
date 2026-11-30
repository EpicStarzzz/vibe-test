import streamlit as st

CSS = """
<style>
#MainMenu, footer {visibility: hidden;}
.block-container {padding-top: 2rem; max-width: 1200px;}
.cc-hero {background: linear-gradient(135deg,#4F46E5 0%,#7C3AED 100%); color:#fff; border-radius:20px;
  padding:2.2rem 2rem; margin-bottom:1.2rem;}
.cc-hero h1 {color:#fff; margin:0 0 .3rem 0; font-size:2.2rem;}
.cc-hero p {margin:0; opacity:.92; font-size:1.05rem;}
.cc-badge {display:inline-block; padding:2px 10px; border-radius:999px; font-size:.75rem; font-weight:600;
  background:#EEF2FF; color:#4338CA; margin-right:6px;}
.cc-badge.muted {background:#F1F5F9; color:#475569;}
.cc-badge.ok {background:#DCFCE7; color:#166534;}
.cc-badge.warn {background:#FEF3C7; color:#92400E;}
.cc-badge.bad {background:#FEE2E2; color:#991B1B;}
.cc-title {font-weight:700; font-size:1.02rem; margin:.4rem 0 .1rem 0; line-height:1.25;}
.cc-price {color:#4F46E5; font-weight:700; margin-bottom:.2rem;}
.cc-meta {color:#64748B; font-size:.82rem;}
.cc-noimg {height:150px; display:flex; align-items:center; justify-content:center; font-size:3rem;
  background:#F1F5F9; border-radius:12px;}
.cc-text {white-space:pre-wrap; line-height:1.55;}
div[data-testid="stImage"] img {aspect-ratio:4/3; object-fit:cover; border-radius:12px;}
div[data-testid="stVerticalBlockBorderWrapper"] {border-radius:16px;}
</style>
"""


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def badge(text: str, kind: str = "") -> str:
    from utils.helpers import safe_html
    return f'<span class="cc-badge {kind}">{safe_html(text)}</span>'
