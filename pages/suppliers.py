
import streamlit as st
import pandas as pd
from database import execute, get_suppliers


def show_suppliers():
    st.header("🏭 Supplier Management")

    tab1, tab2 = st.tabs(["Add Supplier", "Supplier Records"])

    with tab1:
        with st.form("supplier_form"):
            name = st.text_input("Supplier Name")
            contact = st.text_input("Contact Person")
            email = st.text_input("Email Address")
            phone = st.text_input("Phone Number")
            address = st.text_area("Address")

            submitted = st.form_submit_button(
                "Add Supplier",
                use_container_width=True
            )

            if submitted:
                if not name.strip():
                    st.error("Supplier name is required.")
                else:
                    execute(
                        """INSERT INTO suppliers
                        (name, contact, email, phone, address)
                        VALUES (?, ?, ?, ?, ?)""",
                        (name, contact, email, phone, address)
                    )
                    st.success("Supplier added successfully!")
                    st.rerun()

    with tab2:
        suppliers = get_suppliers()

        if suppliers:
            st.dataframe(
                pd.DataFrame(suppliers),
                use_container_width=True,
                hide_index=True
            )

            ids = [s["id"] for s in suppliers]
            selected = st.selectbox("Select Supplier ID", ids)

            supplier = next(
                s for s in suppliers if s["id"] == selected
            )

            with st.expander("Edit Supplier"):
                with st.form("edit_supplier"):
                    name = st.text_input("Name", supplier["name"])
                    contact = st.text_input(
                        "Contact", supplier["contact"] or ""
                    )
                    email = st.text_input(
                        "Email", supplier["email"] or ""
                    )
                    phone = st.text_input(
                        "Phone", supplier["phone"] or ""
                    )
                    address = st.text_area(
                        "Address", supplier["address"] or ""
                    )

                    if st.form_submit_button("Update Supplier"):
                        if not name.strip():
                            st.error("Name is required.")
                        else:
                            execute("""
                                UPDATE suppliers SET
                                name=?, contact=?, email=?,
                                phone=?, address=?
                                WHERE id=?
                            """, (
                                name, contact, email,
                                phone, address, selected
                            ))
                            st.success("Supplier updated.")
                            st.rerun()

            if st.button("Delete Selected Supplier"):
                linked = any(
                    p["supplier_id"] == selected
                    for p in __import__(
                        "database"
                    ).get_products()
                )

                if linked:
                    st.error(
                        "This supplier is linked to products. "
                        "Remove or reassign those products first."
                    )
                else:
                    execute(
                        "DELETE FROM suppliers WHERE id=?",
                        (selected,)
                    )
                    st.success("Supplier deleted.")
                    st.rerun()
        else:
            st.info("No suppliers registered yet.")
