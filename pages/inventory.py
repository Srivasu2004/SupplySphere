
import streamlit as st
import pandas as pd
from database import get_products, execute


def show_inventory():
    st.header("📋 Inventory Management")

    products = get_products()

    if not products:
        st.info("Add products to manage inventory.")
        return

    total = sum(p["quantity"] for p in products)
    low = [p for p in products if p["quantity"] <= 10]
    out = [p for p in products if p["quantity"] == 0]

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Stock", total)
    c2.metric("Low Stock Items", len(low))
    c3.metric("Out of Stock", len(out))

    st.subheader("Current Inventory")

    df = pd.DataFrame(products)
    st.dataframe(
        df[["id", "name", "sku", "category", "quantity", "price"]],
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Update Stock")

    with st.form("stock_form"):
        product_id = st.selectbox(
            "Select Product",
            [p["id"] for p in products],
            format_func=lambda x: next(
                p["name"] for p in products if p["id"] == x
            )
        )

        action = st.radio(
            "Stock Operation",
            ["Add Stock", "Remove Stock"],
            horizontal=True
        )

        amount = st.number_input(
            "Quantity", min_value=1, step=1
        )

        if st.form_submit_button("Update Inventory"):
            product = next(
                p for p in products if p["id"] == product_id
            )

            if action == "Remove Stock" and amount > product["quantity"]:
                st.error("Insufficient stock.")
            else:
                change = amount if action == "Add Stock" else -amount

                execute(
                    "UPDATE products SET quantity=quantity+? WHERE id=?",
                    (change, product_id)
                )
                st.success("Inventory updated successfully!")
                st.rerun()

    st.subheader("Low Stock Alerts")

    if low:
        st.warning("Products requiring restocking")
        st.dataframe(
            pd.DataFrame(low)[["name", "sku", "quantity"]],
            use_container_width=True,
            hide_index=True
        )
    else:
        st.success("No low stock alerts.")
