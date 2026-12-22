"""Standalone USD Funding Map entry point."""
from importlib import import_module
import streamlit as st

st.set_page_config(
    page_title="USD Funding Map", page_icon="🗺️", layout="wide",
    initial_sidebar_state="collapsed",
)

from components.styles import render_header, render_footer
from components.market_map import draw_map  # repo investor order and OFR entity categories
from sections.registry import SECTIONS

render_header()
with st.container(key="transaction_selector", border=True):
    selected = st.selectbox(
        "Choose a transaction type 👇",
        list(SECTIONS),
        index=None,
        placeholder="Select a market or transaction…",
        key="market",
    )
    st.caption("Select an option to reveal the funding connections on the map below.")
# Start with the institutional map only; load each market after selection.
if selected is None:
    st.image(draw_map(None), width="stretch")
else:
    import_module(SECTIONS[selected]).render()

render_footer()
