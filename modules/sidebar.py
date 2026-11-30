
import streamlit as st

MENU = {
    "Dashboard": "📊",
    "Suppliers": "🏭",
    "Products": "📦",
    "Inventory": "📋",
    "Purchase Orders": "🛒",
    "Sales Orders": "💰",
    "Deliveries": "🚚",
    "Reports": "📈"
}


def show_sidebar():
    st.sidebar.title("📦 SupplySphere")

    for page, icon in MENU.items():
        if st.sidebar.button(
            f"{icon} {page}",
            use_container_width=True,
            key=f"sidebar_{page}"
        ):
            st.session_state.page = page
            st.rerun()
