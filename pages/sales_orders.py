
import streamlit as st
import pandas as pd
from datetime import date

from database import get_products, get_sales_orders, execute


def show_sales_orders():
    st.header("💰 Sales Order Management")

    products = get_products()

    tab1, tab2 = st.tabs(["Create Sales Order", "Sales Records"])

    with tab1:
        if not products:
            st.warning("Add products first.")
        else:
            with st.form("sales_form"):
                customer = st.text_input("Customer Name")

                product_map = {
                    p["id"]: p for p in products
                }

                product_id = st.selectbox(
                    "Product",
                    list(product_map),
                    format_func=lambda x: product_map[x]["name"]
                )

                quantity = st.number_input(
                    "Quantity", min_value=1, step=1
                )

                status = st.selectbox(
                    "Status", ["Pending", "Completed", "Cancelled"]
                )

                submitted = st.form_submit_button("Create Sales Order")

                if submitted:
                    product = product_map[product_id]

                    if not customer.strip():
                        st.error("Customer name is required.")
                    elif quantity > product["quantity"]:
                        st.error("Insufficient inventory.")
                    else:
                        total = quantity * product["price"]

                        execute("""
                            INSERT INTO sales_orders
                            (customer, product_id, quantity,
                             total, status, order_date)
                            VALUES (?, ?, ?, ?, ?, ?)
                        """, (
                            customer, product_id, quantity,
                            total, status, str(date.today())
                        ))

                        if status == "Completed":
                            execute("""
                                UPDATE products
                                SET quantity=quantity-?
                                WHERE id=?
                            """, (quantity, product_id))

                        st.success("Sales order created!")
                        st.rerun()

    with tab2:
        orders = get_sales_orders()

        if orders:
            st.dataframe(
                pd.DataFrame(orders),
                use_container_width=True,
                hide_index=True
            )

            ids = [o["id"] for o in orders]
            selected = st.selectbox("Select Sales Order ID", ids)

            order = next(
                o for o in orders if o["id"] == selected
            )

            status = st.selectbox(
                "New Status",
                ["Pending", "Completed", "Cancelled"],
                index=[
                    "Pending", "Completed", "Cancelled"
                ].index(order["status"])
            )

            if st.button("Update Sales Order"):
                if order["status"] == "Completed" and status != "Completed":
                    st.error("Completed sales orders cannot be reversed.")
                elif order["status"] == "Completed":
                    st.info("Order is already completed.")
                elif status == "Completed":
                    product = next(
                        (p for p in products
                         if p["id"] == order["product_id"]),
                        None
                    )

                    if not product or product["quantity"] < order["quantity"]:
                        st.error("Insufficient inventory.")
                    else:
                        execute("""
                            UPDATE products SET quantity=quantity-?
                            WHERE id=?
                        """, (order["quantity"], order["product_id"]))

                        execute(
                            "UPDATE sales_orders SET status=? WHERE id=?",
                            (status, selected)
                        )
                        st.success("Sales order completed!")
                        st.rerun()
                else:
                    execute(
                        "UPDATE sales_orders SET status=? WHERE id=?",
                        (status, selected)
                    )
                    st.success("Sales order updated!")
                    st.rerun()
        else:
            st.info("No sales orders available.")
