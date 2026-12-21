"""Common Streamlit page header and styles."""
import streamlit as st


def render_header():
    st.markdown("""
    <style>
    [data-testid="stMainBlockContainer"] {max-width: none; padding-top: 2rem;}
    .map-intro {border-bottom:1px solid #9caaa6;padding-bottom:14px;margin-bottom:18px;}
    .map-intro h1 {font-family:Georgia,serif;font-weight:500;font-size:clamp(2rem,4vw,3.3rem);line-height:1.12;margin:5px 0 12px;}
    .map-kicker {font-size:.73rem;letter-spacing:.15em;text-transform:uppercase;color:#54867a;font-weight:700;}
    .map-intro p {max-width:900px;line-height:1.55;margin:0;}
    .map-detail {border-left:3px solid #54867a;padding:10px 14px;margin:8px 0 16px;background:rgba(84,134,122,.09);border-radius:3px;}
    </style>
    <div class="map-intro">
    <div class="map-kicker">Veridelisi · Money markets</div>
    <h1>Mapping U.S. Dollar Funding</h1>
    <p>Explore the Federal Reserve, onshore institutions and offshore dollar markets. Choose a transaction type below to reveal its connections.</p>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("[VeriDelisi research dashboard](https://veridelisi.streamlit.app/) · [Research notes](https://veridelisi.substack.com/)")
