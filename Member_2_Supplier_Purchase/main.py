from supplier import Supplier, SUPPLIER_CATEGORIES
from supplier_manager import SupplierManager


def load_sample_suppliers(manager):
    manager.add_supplier(Supplier("S201", "TechSource Ltd", "0300-1112233", "sales@techsource.com", "Lahore", "Electronics"))
    manager.add_supplier(Supplier("S202", "ComfortWood Co", "0321-4445566", "orders@comfortwood.com", "Karachi", "Furniture"))
    manager.add_supplier(Supplier("S203", "PaperCraft Hub", "0333-7778899", "info@papercraft.com", "Islamabad", "Stationery"))


def run_menu():
    manager = SupplierManager()
    load_sample_suppliers(manager)

    while True:
        print("\n--- MEMBER 2: SUPPLIER & PURCHASE MENU ---")
        print("1. View All Suppliers")
        print("2. Add Supplier")
        print("3. Search Supplier by ID")
        print("4. Search Supplier by Name")
        print("5. Update Supplier")
        print("6. Delete Supplier")
        print("7. Exit")

        choice = input("Enter choice (1-7): ").strip()

        if choice == "1":
            manager.view_all_suppliers()
        elif choice == "2":
            sid = input("Supplier ID: ").strip()
            name = input("Name: ").strip()
            phone = input("Phone: ").strip()
            email = input("Email: ").strip()
            address = input("Address: ").strip()
            print("Specialties:", ", ".join(SUPPLIER_CATEGORIES))
            spec = input("Specialty: ").strip()
            manager.add_supplier(Supplier(sid, name, phone, email, address, spec))
        elif choice == "3":
            sid = input("Enter Supplier ID: ").strip()
            found = manager.search_supplier_by_id(sid)
            if found is not None:
                found.display_supplier()
            else:
                print("Supplier not found.")
        elif choice == "4":
            query = input("Enter Supplier Name: ").strip()
            results = manager.search_supplier_by_name(query)
            if len(results) == 0:
                print("No matching suppliers found.")
            else:
                for item in results:
                    item.display_supplier()
        elif choice == "5":
            sid = input("Enter Supplier ID to update: ").strip()
            name = input("New Name (leave blank to keep): ").strip()
            phone = input("New Phone (leave blank to keep): ").strip()
            email = input("New Email (leave blank to keep): ").strip()
            address = input("New Address (leave blank to keep): ").strip()
            spec = input("New Specialty (leave blank to keep): ").strip()
            manager.update_supplier(
                sid,
                name=name if name != "" else None,
                phone=phone if phone != "" else None,
                email=email if email != "" else None,
                address=address if address != "" else None,
                specialty=spec if spec != "" else None,
            )
        elif choice == "6":
            sid = input("Enter Supplier ID to delete: ").strip()
            confirm = input("Confirm delete? (y/n): ").strip()
            manager.delete_supplier(sid, confirm)
        elif choice == "7":
            print("Exiting Supplier & Purchase Module.")
            break
        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    run_menu()
