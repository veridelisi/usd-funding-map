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
    .st-key-transaction_selector {
        background: #f0f7f4;
        border: 2px solid #287568 !important;
        border-radius: 12px;
        padding: 8px;
    }
    .st-key-transaction_selector [data-testid="stWidgetLabel"] p {
        font-size: 1.35rem !important;
        font-weight: 750 !important;
        color: #174a40;
    }
    .st-key-transaction_selector [data-baseweb="select"] > div {
        min-height: 50px;
        border: 2px solid #287568;
        border-radius: 8px;
        background: #fff;
    }
    .st-key-transaction_selector [data-baseweb="select"] {
        font-size: 1.05rem;
    }
    .st-key-transaction_selector [data-baseweb="select"]:focus-within > div {
        box-shadow: 0 0 0 3px rgba(40,117,104,.20);
    }
    .map-detail {border-left:3px solid #54867a;padding:10px 14px;margin:8px 0 16px;background:rgba(84,134,122,.09);border-radius:3px;}
    .map-footer {text-align:center; padding: 8px 0 18px; line-height:1.8; color:#54635e;}
    .map-footer a {color:#287568; font-weight:600; text-decoration:none;}
    .map-footer a:hover {text-decoration:underline;}
    .map-footer .signature {font-size:.85rem; margin-top:5px;}
    </style>
    <div class="map-intro">
    <div class="map-kicker">Veridelisi · Money markets</div>
    <h1>Mapping U.S. Dollar Funding</h1>
    <p>Explore the Federal Reserve, onshore institutions and offshore dollar markets.</p>
    </div>
    """, unsafe_allow_html=True)

def render_footer():
    st.divider()
    st.markdown("""
    <div class="map-footer">
      <a href="https://veridelisi.streamlit.app/" target="_blank" rel="noopener noreferrer">VeriDelisi research dashboard</a>
      ·
      <a href="https://veridelisi.substack.com/" target="_blank" rel="noopener noreferrer">Research notes</a>
      <div class="signature">Engin Yılmaz · 2026 · Ankara</div>
    </div>
    """, unsafe_allow_html=True)
