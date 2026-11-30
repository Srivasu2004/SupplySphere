
import streamlit as st
import pandas as pd
import plotly.express as px

from database import (
    get_products, get_suppliers,
    get_purchase_orders, get_sales_orders,
    get_deliveries
)


def show_reports():
    st.header("📈 Supply Chain Reports")

    products = get_products()
    suppliers = get_suppliers()
    purchases = get_purchase_orders()
    sales = get_sales_orders()
    deliveries = get_deliveries()

    tab1, tab2, tab3 = st.tabs([
        "Inventory Report",
        "Order Report",
        "Delivery Report"
    ])

    with tab1:
        if products:
            df = pd.DataFrame(products)
            df["inventory_value"] = df["price"] * df["quantity"]

            st.metric(
                "Total Inventory Value",
                f"₹{df['inventory_value'].sum():,.2f}"
            )

            st.dataframe(
                df[[
                    "name", "sku", "category",
                    "quantity", "price", "inventory_value"
                ]],
                use_container_width=True,
                hide_index=True
            )

            fig = px.bar(
                df,
                x="name",
                y="quantity",
                color="category",
                title="Product Stock Report"
            )
            st.plotly_chart(fig, use_container_width=True)

            st.download_button(
                "Download Inventory CSV",
                df.to_csv(index=False).encode("utf-8"),
                "inventory_report.csv",
                "text/csv"
            )
        else:
            st.info("No inventory records.")

    with tab2:
        st.subheader("Purchase Orders")
        if purchases:
            st.dataframe(
                pd.DataFrame(purchases),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No purchase orders.")

        st.subheader("Sales Orders")
        if sales:
            df = pd.DataFrame(sales)
            st.dataframe(df, use_container_width=True, hide_index=True)

            st.metric(
                "Total Sales",
                f"₹{df[df['status'] == 'Completed']['total'].sum():,.2f}"
            )
        else:
            st.info("No sales orders.")

    with tab3:
        if deliveries:
            df = pd.DataFrame(deliveries)
            st.dataframe(df, use_container_width=True, hide_index=True)

            fig = px.pie(
                df,
                names="status",
                title="Delivery Status Distribution"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No delivery records.")

    st.divider()

    st.subheader("Supplier Summary")
    if suppliers:
        st.dataframe(
            pd.DataFrame(suppliers),
            use_container_width=True,
            hide_index=True
        )

    st.caption("SupplySphere | Business Analytics & Reports")
