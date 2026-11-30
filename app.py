
import streamlit as st

from config import APP_NAME, APP_ICON, PAGE_TITLE
from database import initialize_database

from pages.dashboard import show_dashboard
from pages.suppliers import show_suppliers
from pages.products import show_products
from pages.inventory import show_inventory
from pages.purchase_orders import show_purchase_orders
from pages.sales_orders import show_sales_orders
from pages.deliveries import show_deliveries
from pages.reports import show_reports


st.set_page_config(
    page_title=PAGE_TITLE,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded"
)

initialize_database()

st.markdown("""
<style>
.stApp {
    background-color: #f4f7fb;
}
[data-testid="stSidebar"] {
    background-color: #10243a;
}
[data-testid="stSidebar"] * {
    color: white !important;
}
.main-title {
    font-size: 32px;
    font-weight: 800;
    color: #123456;
}
.subtitle {
    color: #64748b;
    font-size: 15px;
}
div.stButton > button {
    border-radius: 8px;
}
</style>
""", unsafe_allow_html=True)

if "page" not in st.session_state:
    st.session_state.page = "Dashboard"

with st.sidebar:
    st.title("📦 SupplySphere")
    st.caption("Supply Chain Management")

    st.divider()

    menu = {
        "Dashboard": "📊",
        "Suppliers": "🏭",
        "Products": "📦",
        "Inventory": "📋",
        "Purchase Orders": "🛒",
        "Sales Orders": "💰",
        "Deliveries": "🚚",
        "Reports": "📈"
    }

    for page, icon in menu.items():
        if st.button(
            f"{icon}  {page}",
            key=f"nav_{page}",
            use_container_width=True
        ):
            st.session_state.page = page
            st.rerun()

    st.divider()
    st.caption("SupplySphere v1.0")
    st.caption("Inventory & Logistics Platform")

st.markdown(
    f'<div class="main-title">{APP_ICON} {APP_NAME}</div>',
    unsafe_allow_html=True
)
st.markdown(
    '<div class="subtitle">Manage your entire supply chain in one place.</div>',
    unsafe_allow_html=True
)

st.divider()

pages = {
    "Dashboard": show_dashboard,
    "Suppliers": show_suppliers,
    "Products": show_products,
    "Inventory": show_inventory,
    "Purchase Orders": show_purchase_orders,
    "Sales Orders": show_sales_orders,
    "Deliveries": show_deliveries,
    "Reports": show_reports
}

pages[st.session_state.page]()
