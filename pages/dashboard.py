
import streamlit as st
import pandas as pd
import plotly.express as px

from database import (
    get_products,
    get_suppliers,
    get_purchase_orders,
    get_sales_orders,
    get_deliveries
)


def show_dashboard():
    st.header("📊 Dashboard")
    st.write("Overview of your supply chain operations.")

    products = get_products()
    suppliers = get_suppliers()
    purchases = get_purchase_orders()
    sales = get_sales_orders()
    deliveries = get_deliveries()

    total_stock = sum(p["quantity"] for p in products)
    inventory_value = sum(
        p["price"] * p["quantity"] for p in products
    )
    revenue = sum(
        s["total"] for s in sales if s["status"] == "Completed"
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Products", len(products))
    c2.metric("Total Suppliers", len(suppliers))
    c3.metric("Stock Units", total_stock)
    c4.metric("Inventory Value", f"₹{inventory_value:,.2f}")

    st.divider()

    c5, c6, c7 = st.columns(3)
    c5.metric("Purchase Orders", len(purchases))
    c6.metric("Sales Orders", len(sales))
    c7.metric("Deliveries", len(deliveries))

    st.subheader("Business Analytics")

    col1, col2 = st.columns(2)

    with col1:
        if products:
            df = pd.DataFrame(products)
            category = df.groupby("category")["quantity"].sum()
            fig = px.pie(
                values=category.values,
                names=category.index,
                title="Inventory by Category",
                hole=0.4
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Add products to view inventory analytics.")

    with col2:
        if sales:
            df = pd.DataFrame(sales)
            fig = px.bar(
                df,
                x="product_name",
                y="total",
                color="status",
                title="Sales Order Analysis"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Sales analytics will appear here.")

    st.subheader("Low Stock Alerts")

    low_stock = [
        p for p in products if p["quantity"] <= 10
    ]

    if low_stock:
        st.warning(f"{len(low_stock)} products have low stock.")
        st.dataframe(
            pd.DataFrame(low_stock)[
                ["name", "sku", "quantity", "category"]
            ],
            use_container_width=True,
            hide_index=True
        )
    else:
        st.success("All products have sufficient stock.")

    st.subheader("Completed Sales Revenue")
    st.metric("Total Revenue", f"₹{revenue:,.2f}")
