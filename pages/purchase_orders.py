
import streamlit as st
import pandas as pd
from datetime import date

from database import (
    get_suppliers, get_products,
    get_purchase_orders, execute, update_stock
)


def show_purchase_orders():
    st.header("🛒 Purchase Order Management")

    suppliers = get_suppliers()
    products = get_products()

    tab1, tab2 = st.tabs(["Create Order", "Order Records"])

    with tab1:
        if not suppliers or not products:
            st.warning("Add suppliers and products first.")
        else:
            with st.form("purchase_form"):
                supplier_map = {
                    s["id"]: s["name"] for s in suppliers
                }
                product_map = {
                    p["id"]: p for p in products
                }

                supplier_id = st.selectbox(
                    "Supplier",
                    list(supplier_map),
                    format_func=lambda x: supplier_map[x]
                )

                product_id = st.selectbox(
                    "Product",
                    list(product_map),
                    format_func=lambda x: product_map[x]["name"]
                )

                quantity = st.number_input(
                    "Quantity", min_value=1, step=1
                )

                status = st.selectbox(
                    "Status", ["Pending", "Approved", "Completed", "Cancelled"]
                )

                submitted = st.form_submit_button("Create Purchase Order")

                if submitted:
                    product = product_map[product_id]
                    total = product["price"] * quantity

                    execute("""
                        INSERT INTO purchase_orders
                        (supplier_id, product_id, quantity,
                         total, status, order_date)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (
                        supplier_id, product_id,
                        quantity, total, status, str(date.today())
                    ))

                    if status == "Completed":
                        update_stock(product_id, quantity)

                    st.success("Purchase order created!")
                    st.rerun()

    with tab2:
        orders = get_purchase_orders()

        if orders:
            st.dataframe(
                pd.DataFrame(orders),
                use_container_width=True,
                hide_index=True
            )

            ids = [o["id"] for o in orders]
            selected = st.selectbox("Select Order ID", ids)

            order = next(
                o for o in orders if o["id"] == selected
            )

            new_status = st.selectbox(
                "Update Status",
                ["Pending", "Approved", "Completed", "Cancelled"],
                index=[
                    "Pending", "Approved",
                    "Completed", "Cancelled"
                ].index(order["status"])
            )

            if st.button("Update Purchase Order"):
                if order["status"] == "Completed" and new_status != "Completed":
                    st.error("Completed orders cannot be reversed here.")
                elif order["status"] == "Completed":
                    st.info("Order is already completed.")
                else:
                    execute(
                        "UPDATE purchase_orders SET status=? WHERE id=?",
                        (new_status, selected)
                    )

                    if new_status == "Completed":
                        update_stock(
                            order["product_id"],
                            order["quantity"]
                        )

                    st.success("Order status updated!")
                    st.rerun()
        else:
            st.info("No purchase orders available.")
