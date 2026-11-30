
def calculate_inventory_value(products):
    return sum(
        p["price"] * p["quantity"]
        for p in products
    )


def calculate_total_stock(products):
    return sum(p["quantity"] for p in products)


def get_low_stock(products, limit=10):
    return [
        p for p in products
        if p["quantity"] <= limit
    ]


def calculate_sales_revenue(sales):
    return sum(
        s["total"] for s in sales
        if s["status"] == "Completed"
    )
