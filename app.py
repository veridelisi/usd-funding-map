"""Standalone USD Funding Map entry point."""
from importlib import import_module
import streamlit as st

st.set_page_config(
    page_title="USD Funding Map", page_icon="🗺️", layout="wide",
    initial_sidebar_state="collapsed",
)

from components.styles import render_header
from sections.registry import SECTIONS

render_header()
selected = st.selectbox("Transaction type", list(SECTIONS), key="market")
# Only the active section is imported and rendered.
import_module(SECTIONS[selected]).render()

st.divider()
st.caption("Engin Yılmaz · 2026 · Ankara")
