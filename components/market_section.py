"""Shared market presentation; invoked only for the active section."""
from html import escape
import streamlit as st
from components.transactions import NODES, TRANSACTIONS
from components.market_map import draw_map


def render_market(selected, explanation=None, extra=None):
    if selected == "All relationships":
        detail = "Overview of selected funding channels. Choose a transaction to focus on its routes."
    else:
        detail = TRANSACTIONS[selected][2]
    st.markdown(
        f'<div class="map-detail"><strong>{escape(selected)}</strong><br>{escape(detail)}</div>',
        unsafe_allow_html=True,
    )
    with st.spinner("Rendering relationship map…"):
        st.image(draw_map(selected), width="stretch")
    if selected == "Fed Repo":
        st.caption("Solid blue · Domestic standing repo, ending at the eligible Banks and Dealers group. These are illustrative channels.")
    elif selected == "Reserve balances":
        st.caption("Solid red · Depository reserve balances. Dashed red · Possible FHLB funding and Treasury payments through banks. Gray · Other deposits at the Fed and the Treasury General Account (TGA). These are illustrative channels.")
    else:
        st.caption("Illustrative relationships without amounts. Arrows follow cash unless the transaction description specifies securities or an exchange.")

    with st.expander("More Detailed Explanation"):
        if explanation is not None:
            if extra is not None:
                intro, rest = explanation.split("### Who is connected?", 1)
                st.markdown(intro)
                extra()
                st.markdown("### Who is connected?" + rest)
            else:
                st.markdown(explanation)
        elif selected == "All relationships":
            st.write("Select a transaction type above to explore its participants and connections.")
        else:
            _, pairs, description = TRANSACTIONS[selected]
            st.markdown("### Participants and relationships")
            st.write(description)
            participants = dict.fromkeys(node for pair in pairs for node in pair)
            st.markdown("**Institutions and balance-sheet items**")
            for node in participants:
                st.markdown(f"- {NODES[node][4]}")
            st.caption("These are selected participants in the schematic.")
