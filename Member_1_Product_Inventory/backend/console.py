from shared.console_utils import (
    confirm_action,
    format_rs,
    print_header,
    print_mro,
    read_float,
    read_int,
    read_non_empty,
)
from shared.http_utils import AppError

from .models import CATEGORIES, PRODUCT_TYPES


def run_console_menu(registry, manager):
    while True:
        print_header("MEMBER 1: PRODUCT & INVENTORY MANAGEMENT")
        print("1. View All Products")
        print("2. Add Product")
        print("3. Search Product (ID or Name)")
        print("4. Update Product")
        print("5. Delete Product")
        print("6. Stock In / Stock Out")
        print("7. Low-Stock Alerts & Visual Bars")
        print("8. Inventory Valuation Report")
        print("9. Polymorphic Summary Report")
        print("10. Show MRO (Product Hierarchy)")
        print("0. Back to Main Menu")

        choice = input("\nEnter choice: ").strip()
        try:
            if choice == "1":
                sort_by = input("Sort by (product_id/name/selling_price/quantity) [product_id]: ").strip() or "product_id"
                category = input(f"Filter category ({', '.join(CATEGORIES)} or All) [All]: ").strip() or "All"
                products = manager.view_all_products(category=category, sort_by=sort_by)
                if not products:
                    print("No matching products found.")
                else:
                    print(f"\n{'ID':<7} {'Name':<22} {'Type':<18} {'Category':<12} {'Sell':>12} {'Qty':>6}")
                    print("-" * 83)
                    for p in products:
                        print(f"{p.product_id:<7} {p.name:<22} {p.__class__.__name__:<18} {p.category:<12} {format_rs(p.selling_price):>12} {p.quantity:>6}")
            elif choice == "2":
                print("Types:", ", ".join(PRODUCT_TYPES.keys()))
                ptype = input("Product Type [Product]: ").strip() or "Product"
                name = read_non_empty("Product Name: ")
                print("Categories:", ", ".join(CATEGORIES))
                cat = read_non_empty("Category: ")
                buy = read_float("Purchase Price (Rs.): ", min_value=0)
                sell = read_float("Selling Price (Rs.): ", min_value=0)
                qty = read_int("Quantity: ", min_value=0)
                min_stock = read_int("Minimum Stock: ", min_value=0)
                payload = {
                    "product_type": ptype,
                    "name": name,
                    "category": cat,
                    "purchase_price": buy,
                    "selling_price": sell,
                    "quantity": qty,
                    "minimum_stock": min_stock,
                }
                if ptype == "PerishableProduct":
                    payload["expiry_date"] = read_non_empty("Expiry Date (YYYY-MM-DD): ")
                elif ptype == "ElectronicProduct":
                    payload["warranty_months"] = read_int("Warranty Months: ", min_value=0)
                elif ptype == "TrackedProduct":
                    payload["sku"] = read_non_empty("SKU: ")
                    payload["discount_percent"] = read_float("Promo Discount (%): ", min_value=0, max_value=100)
                created = manager.add_product(payload)
                print(f"Added: {created.display_details()}")
            elif choice == "3":
                term = read_non_empty("Enter Product ID or Name: ")
                exact = manager.search_product_by_id(term)
                if exact:
                    print(exact.display_details())
                else:
                    matches = manager.search_product_by_name(term)
                    if not matches:
                        print("No matching products found.")
                    for item in matches:
                        print(item.display_details())
            elif choice == "4":
                pid = read_non_empty("Product ID to update: ")
                updates = {}
                name = read_non_empty("New Name (blank to keep): ", allow_blank=True)
                if name:
                    updates["name"] = name
                cat = read_non_empty("New Category (blank to keep): ", allow_blank=True)
                if cat:
                    updates["category"] = cat
                sell = read_float("New Selling Price (blank to keep): ", min_value=0, allow_blank=True)
                if sell is not None:
                    updates["selling_price"] = sell
                qty = read_int("New Quantity (blank to keep): ", min_value=0, allow_blank=True)
                if qty is not None:
                    updates["quantity"] = qty
                updated = manager.update_product(pid, updates)
                print(f"Updated: {updated.display_details()}")
            elif choice == "5":
                pid = read_non_empty("Product ID to delete: ")
                if confirm_action(f"Delete product {pid}? (y/n): "):
                    manager.delete_product(pid)
                    print(f"Product {pid} deleted.")
                else:
                    print("Deletion cancelled.")
            elif choice == "6":
                pid = read_non_empty("Product ID: ")
                action = input("Action (in/out): ").strip().lower()
                amt = read_int("Amount: ", min_value=1)
                if action == "in":
                    item = manager.stock_in(pid, amt)
                elif action == "out":
                    item = manager.stock_out(pid, amt)
                else:
                    print("Invalid action. Enter 'in' or 'out'.")
                    continue
                print(f"Stock updated: {item.name} -> {item.quantity} units")
            elif choice == "7":
                low = manager.low_stock_alerts()
                print(manager.format_stock_bars())
                print(f"\nLow-Stock Alerts: {len(low)} item(s)")
                for item in low:
                    print(f"  ALERT: {item.display_details()}")
            elif choice == "8":
                val = manager.total_inventory_valuation()
                print_header("INVENTORY VALUATION REPORT")
                print(f"Total Products     : {val['total_products']}")
                print(f"Total Units        : {val['total_units']}")
                print(f"Cost Value         : {format_rs(val['total_cost_value'])}")
                print(f"Retail Value       : {format_rs(val['total_retail_value'])}")
                print(f"Polymorphic Value  : {format_rs(val['total_polymorphic_value'])}")
                print(f"Potential Profit   : {format_rs(val['potential_profit'])}")
            elif choice == "9":
                print_header("POLYMORPHIC SUMMARY REPORT")
                for line in manager.get_summary_lines():
                    print(" -", line)
            elif choice == "10":
                print_mro(list(PRODUCT_TYPES.values()) + [type(manager)])
            elif choice == "0":
                break
            else:
                print("Invalid choice. Please try again.")
        except AppError as exc:
            print(f"Error: {exc.message}")
