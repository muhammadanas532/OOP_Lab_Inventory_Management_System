from supplier import Supplier, SUPPLIER_CATEGORIES


class SupplierManager:
    def __init__(self):
        self.suppliers = []

    def add_supplier(self, supplier):
        for existing in self.suppliers:
            if existing.supplier_id == supplier.supplier_id:
                print(f"Supplier ID {supplier.supplier_id} already exists.")
                return False
        self.suppliers.append(supplier)
        print(f"Supplier '{supplier.name}' added successfully.")
        return True

    def view_all_suppliers(self):
        if len(self.suppliers) == 0:
            print("No suppliers registered.")
            return
        print("\n" + "=" * 105)
        print(f"{'ID':<8} {'Name':<22} {'Phone':<16} {'Email':<26} {'Specialty':<14} {'Address':<16}")
        print("-" * 105)
        for supplier in self.suppliers:
            print(
                f"{supplier.supplier_id:<8} "
                f"{supplier.name:<22} "
                f"{supplier.phone:<16} "
                f"{supplier.email:<26} "
                f"{supplier.specialty:<14} "
                f"{supplier.address:<16}"
            )
        print("=" * 105)

    def search_supplier_by_id(self, supplier_id):
        for supplier in self.suppliers:
            if supplier.supplier_id.lower() == supplier_id.lower():
                return supplier
        return None

    def search_supplier_by_name(self, name_query):
        matches = []
        for supplier in self.suppliers:
            if name_query.lower() in supplier.name.lower():
                matches.append(supplier)
        return matches

    def update_supplier(self, supplier_id, name=None, phone=None, email=None, address=None, specialty=None):
        supplier = self.search_supplier_by_id(supplier_id)
        if supplier is None:
            print(f"Supplier ID {supplier_id} not found.")
            return False
        if name is not None and name != "":
            supplier.name = name
        if phone is not None and phone != "":
            supplier.phone = phone
        if email is not None and email != "":
            supplier.email = email
        if address is not None and address != "":
            supplier.address = address
        if specialty is not None and specialty in SUPPLIER_CATEGORIES:
            supplier.specialty = specialty
        print(f"Supplier {supplier_id} updated successfully.")
        return True

    def delete_supplier(self, supplier_id, confirm="y"):
        supplier = self.search_supplier_by_id(supplier_id)
        if supplier is None:
            print(f"Supplier ID {supplier_id} not found.")
            return False
        if confirm.lower() == "y":
            self.suppliers.remove(supplier)
            print(f"Supplier {supplier_id} deleted successfully.")
            return True
        print("Deletion cancelled.")
        return False
