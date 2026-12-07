"""The source files of the shop: one CSV file per table, with these columns in this order."""

TABLES: dict[str, tuple[str, ...]] = {
    "customers": ("customer_id", "full_name", "email", "country", "created_at"),
    "products": ("product_id", "name", "category", "unit_price"),
    "orders": ("order_id", "customer_id", "order_date", "status", "total_amount"),
    "order_lines": ("order_id", "line_number", "product_id", "quantity", "unit_price"),
}
