
import streamlit as st
import pandas as pd

from database import execute, get_products, get_suppliers


def show_products():
    st.header("📦 Product Management")

    suppliers = get_suppliers()
    supplier_options = {
        s["id"]: s["name"] for s in suppliers
    }

    tab1, tab2 = st.tabs(["Add Product", "Product Records"])

    with tab1:
        with st.form("product_form"):
            name = st.text_input("Product Name")
            sku = st.text_input("SKU / Product Code")
            category = st.selectbox(
                "Category",
                ["Electronics", "Clothing", "Food",
                 "Furniture", "Medical", "Other"]
            )
            price = st.number_input(
                "Unit Price (₹)", min_value=0.0
            )
            quantity = st.number_input(
                "Initial Quantity", min_value=0, step=1
            )

            supplier_id = st.selectbox(
                "Supplier",
                options=list(supplier_options),
                format_func=lambda x: supplier_options[x],
                index=None,
                placeholder="Select a supplier"
            ) if suppliers else None

            submitted = st.form_submit_button("Add Product")

            if submitted:
                if not name.strip() or not sku.strip():
                    st.error("Product name and SKU are required.")
                else:
                    try:
                        execute("""
                            INSERT INTO products
                            (name, sku, category, price,
                             quantity, supplier_id)
                            VALUES (?, ?, ?, ?, ?, ?)
                        """, (
                            name, sku, category, price,
                            quantity, supplier_id
                        ))
                        st.success("Product added successfully!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Unable to add product: {e}")

    with tab2:
        products = get_products()

        if products:
            st.dataframe(
                pd.DataFrame(products),
                use_container_width=True,
                hide_index=True
            )

            product_ids = [p["id"] for p in products]
            selected = st.selectbox(
                "Select Product ID", product_ids
            )

            product = next(
                p for p in products if p["id"] == selected
            )

            with st.expander("Edit Product"):
                with st.form("edit_product"):
                    name = st.text_input("Name", product["name"])
                    category = st.text_input(
                        "Category", product["category"] or ""
                    )
                    price = st.number_input(
                        "Price",
                        min_value=0.0,
                        value=float(product["price"])
                    )
                    quantity = st.number_input(
                        "Quantity",
                        min_value=0,
                        value=int(product["quantity"])
                    )

                    if st.form_submit_button("Update Product"):
                        if not name.strip():
                            st.error("Product name is required.")
                        else:
                            execute("""
                                UPDATE products
                                SET name=?, category=?,
                                    price=?, quantity=?
                                WHERE id=?
                            """, (
                                name, category, price,
                                quantity, selected
                            ))
                            st.success("Product updated.")
                            st.rerun()

            if st.button("Delete Selected Product"):
                linked = any(
                    p["product_id"] == selected
                    for p in __import__(
                        "database"
                    ).get_purchase_orders()
                ) or any(
                    s["product_id"] == selected
                    for s in __import__(
                        "database"
                    ).get_sales_orders()
                )

                if linked:
                    st.error("This product is linked to an order.")
                else:
                    execute(
                        "DELETE FROM products WHERE id=?",
                        (selected,)
                    )
                    st.success("Product deleted.")
                    st.rerun()
        else:
            st.info("No products available.")
