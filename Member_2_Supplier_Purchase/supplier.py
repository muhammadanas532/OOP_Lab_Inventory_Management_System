SUPPLIER_CATEGORIES = ["Electronics", "Furniture", "Stationery", "Groceries", "Accessories"]


class Supplier:
    def __init__(self, supplier_id, name, phone, email, address, specialty="Electronics"):
        self.supplier_id = supplier_id
        self.name = name
        self.phone = phone
        self.email = email
        self.address = address
        if specialty in SUPPLIER_CATEGORIES:
            self.specialty = specialty
        else:
            self.specialty = "Accessories"

    def display_supplier(self):
        print("=" * 45)
        print(f"Supplier ID : {self.supplier_id}")
        print(f"Name        : {self.name}")
        print(f"Phone       : {self.phone}")
        print(f"Email       : {self.email}")
        print(f"Address     : {self.address}")
        print(f"Specialty   : {self.specialty}")
        print("=" * 45)
