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

from .models import SUPPLIER_CATEGORIES, SUPPLIER_TYPES, PurchaseOrder


def run_console_menu(registry, manager):
    while True:
        print_header("MEMBER 2: SUPPLIER & PURCHASE MANAGEMENT")
        print("1. View All Suppliers")
        print("2. Add Supplier")
        print("3. Search Supplier (ID or Name)")
        print("4. Update Supplier")
        print("5. Delete Supplier")
        print("6. Create Purchase Order")
        print("7. View Purchase Orders")
        print("8. Receive Purchase Order (Replenish Stock)")
        print("9. Cancel Purchase Order")
        print("10. Supplier Performance Summary")
        print("11. Show MRO (Supplier & Order Hierarchy)")
        print("0. Back to Main Menu")

        choice = input("\nEnter choice: ").strip()
        try:
            if choice == "1":
                spec = input(f"Filter specialty ({', '.join(SUPPLIER_CATEGORIES)} or All) [All]: ").strip() or "All"
                items = manager.view_all_suppliers(specialty=spec)
                if not items:
                    print("No matching suppliers found.")
                else:
                    print(f"\n{'ID':<7} {'Name':<24} {'Type':<30} {'Specialty':<13} {'Phone':<15}")
                    print("-" * 92)
                    for s in items:
                        print(f"{s.supplier_id:<7} {s.name:<24} {s.__class__.__name__:<30} {s.specialty:<13} {s.phone:<15}")
            elif choice == "2":
                print("Types:", ", ".join(SUPPLIER_TYPES.keys()))
                stype = input("Supplier Type [LocalSupplier]: ").strip() or "LocalSupplier"
                name = read_non_empty("Supplier Name: ")
                phone = read_non_empty("Phone: ")
                email = read_non_empty("Email: ")
                address = read_non_empty("Address: ")
                print("Specialties:", ", ".join(SUPPLIER_CATEGORIES))
                spec = read_non_empty("Specialty: ")
                payload = {
                    "supplier_type": stype,
                    "name": name,
                    "phone": phone,
                    "email": email,
                    "address": address,
                    "specialty": spec,
                }
                if stype == "LocalSupplier":
                    payload["city"] = read_non_empty("City: ")
                elif stype in ("InternationalSupplier", "VerifiedInternationalSupplier"):
                    payload["country"] = read_non_empty("Country: ")
                    payload["customs_rate"] = read_float("Customs Rate (%): ", min_value=0, max_value=100)
                if stype == "VerifiedInternationalSupplier":
                    payload["verified_by"] = read_non_empty("Verified By: ")
                created = manager.add_supplier(payload)
                print(f"Added: {created.display_details()}")
            elif choice == "3":
                term = read_non_empty("Supplier ID or Name: ")
                found = manager.search_supplier_by_id(term)
                if found:
                    print(found.display_details())
                else:
                    matches = manager.search_supplier_by_name(term)
                    if not matches:
                        print("No matching suppliers found.")
                    for item in matches:
                        print(item.display_details())
            elif choice == "4":
                sid = read_non_empty("Supplier ID to update: ")
                updates = {}
                name = read_non_empty("New Name (blank to keep): ", allow_blank=True)
                if name:
                    updates["name"] = name
                phone = read_non_empty("New Phone (blank to keep): ", allow_blank=True)
                if phone:
                    updates["phone"] = phone
                address = read_non_empty("New Address (blank to keep): ", allow_blank=True)
                if address:
                    updates["address"] = address
                updated = manager.update_supplier(sid, updates)
                print(f"Updated: {updated.display_details()}")
            elif choice == "5":
                sid = read_non_empty("Supplier ID to delete: ")
                if confirm_action(f"Delete supplier {sid}? (y/n): "):
                    manager.delete_supplier(sid)
                    print(f"Supplier {sid} deleted.")
                else:
                    print("Deletion cancelled.")
            elif choice == "6":
                sid = read_non_empty("Supplier ID: ")
                pid = read_non_empty("Product ID: ")
                qty = read_int("Quantity: ", min_value=1)
                cost = read_float("Unit Cost (Rs.): ", min_value=0)
                tax = read_float("Tax Rate (%): ", min_value=0, max_value=100)
                po = manager.create_purchase_order({
                    "supplier_id": sid,
                    "product_id": pid,
                    "quantity": qty,
                    "unit_cost": cost,
                    "tax_rate": tax,
                })
                print(f"Created: {po.display_details()}")
            elif choice == "7":
                orders = manager.view_purchase_orders()
                if not orders:
                    print("No purchase orders recorded.")
                for po in orders:
                    print(po.display_details())
            elif choice == "8":
                oid = read_non_empty("Purchase Order ID to receive: ")
                po = manager.receive_purchase_order(oid)
                print(f"Received: {po.display_details()}")
            elif choice == "9":
                oid = read_non_empty("Purchase Order ID to cancel: ")
                if confirm_action(f"Cancel purchase order {oid}? (y/n): "):
                    po = manager.cancel_purchase_order(oid)
                    print(f"Cancelled: {po.display_details()}")
                else:
                    print("Action aborted.")
            elif choice == "10":
                perf = manager.get_performance_summary()
                print_header("SUPPLIER PERFORMANCE SUMMARY")
                print(f"Total Suppliers : {perf['total_suppliers']}")
                print(f"Total Orders    : {perf['total_orders']} (Received: {perf['received_orders']}, Pending: {perf['pending_orders']})")
                print(f"Total Spend     : {format_rs(perf['total_spend'])}")
                for row in perf["by_supplier"]:
                    print(f"  {row['supplier_id']} {row['name']:<22} Orders: {row['total_orders']} | Spend: {format_rs(row['total_spend'])}")
            elif choice == "11":
                print_mro(list(SUPPLIER_TYPES.values()) + [PurchaseOrder])
            elif choice == "0":
                break
            else:
                print("Invalid choice. Please try again.")
        except AppError as exc:
            print(f"Error: {exc.message}")
