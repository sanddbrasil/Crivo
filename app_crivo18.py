import streamlit as st

st.set_page_config(
    page_title="CRIVO 18 CLEAN CORE — Auditoria científica",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "About": (
            "CRIVO 18 CLEAN CORE — observações com proveniência, contrato científico canônico, "
            "reconciliação determinística, estados independentes e exportação fail-closed."
        )
    },
)

from crivo.ui.app import render

render()
