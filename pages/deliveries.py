
import streamlit as st
import pandas as pd
from datetime import date
from database import (
    get_deliveries, get_purchase_orders,
    get_sales_orders, execute
)


def show_deliveries():
    st.header("🚚 Delivery Management")

    tab1, tab2 = st.tabs(["Create Delivery", "Track Deliveries"])

    with tab1:
        sales = get_sales_orders()
        purchases = get_purchase_orders()

        order_options = {}

        for o in sales:
            order_options[f"Sales #{o['id']}"] = ("Sales", o["id"])

        for o in purchases:
            order_options[f"Purchase #{o['id']}"] = ("Purchase", o["id"])

        if not order_options:
            st.info("Create an order before adding a delivery.")
        else:
            with st.form("delivery_form"):
                selected = st.selectbox(
                    "Select Order", list(order_options)
                )
                tracking = st.text_input("Tracking Number")
                address = st.text_area("Delivery Address")

                status = st.selectbox(
                    "Delivery Status",
                    ["Processing", "Shipped", "In Transit",
                     "Delivered", "Delayed"]
                )

                submitted = st.form_submit_button("Create Delivery")

                if submitted:
                    if not tracking.strip() or not address.strip():
                        st.error("Tracking number and address are required.")
                    else:
                        order_type, order_id = order_options[selected]

                        execute("""
                            INSERT INTO deliveries
                            (order_type, order_id, tracking_number,
                             delivery_address, status, delivery_date)
                            VALUES (?, ?, ?, ?, ?, ?)
                        """, (
                            order_type, order_id, tracking,
                            address, status, str(date.today())
                        ))

                        st.success("Delivery created!")
                        st.rerun()

    with tab2:
        deliveries = get_deliveries()

        if deliveries:
            st.dataframe(
                pd.DataFrame(deliveries),
                use_container_width=True,
                hide_index=True
            )

            ids = [d["id"] for d in deliveries]
            selected_id = st.selectbox("Delivery ID", ids)

            delivery = next(
                d for d in deliveries if d["id"] == selected_id
            )

            status = st.selectbox(
                "Update Delivery Status",
                ["Processing", "Shipped", "In Transit",
                 "Delivered", "Delayed"],
                index=[
                    "Processing", "Shipped",
                    "In Transit", "Delivered", "Delayed"
                ].index(delivery["status"])
            )

            if st.button("Update Delivery"):
                execute(
                    "UPDATE deliveries SET status=? WHERE id=?",
                    (status, selected_id)
                )
                st.success("Delivery status updated!")
                st.rerun()
        else:
            st.info("No delivery records found.")
