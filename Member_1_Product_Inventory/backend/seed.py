def seed_products(registry):
    manager = registry.get_service("inventory")
    if manager is None or len(manager.products) > 0:
        return
    samples = [
        {
            "product_type": "ElectronicProduct",
            "name": "Wireless Mouse",
            "category": "Electronics",
            "purchase_price": 1200,
            "selling_price": 1850,
            "quantity": 45,
            "minimum_stock": 10,
            "warranty_months": 12,
        },
        {
            "product_type": "ElectronicProduct",
            "name": "Mechanical Keyboard",
            "category": "Electronics",
            "purchase_price": 4500,
            "selling_price": 6800,
            "quantity": 8,
            "minimum_stock": 10,
            "warranty_months": 24,
        },
        {
            "product_type": "Product",
            "name": "Ergonomic Office Chair",
            "category": "Furniture",
            "purchase_price": 14000,
            "selling_price": 19500,
            "quantity": 12,
            "minimum_stock": 5,
        },
        {
            "product_type": "PerishableProduct",
            "name": "Green Tea Pack",
            "category": "Groceries",
            "purchase_price": 450,
            "selling_price": 650,
            "quantity": 6,
            "minimum_stock": 12,
            "expiry_date": "2027-03-15",
        },
        {
            "product_type": "TrackedProduct",
            "name": "USB-C Docking Hub",
            "category": "Accessories",
            "purchase_price": 3200,
            "selling_price": 4900,
            "quantity": 18,
            "minimum_stock": 6,
            "sku": "HUB-USBC-05",
            "discount_percent": 10,
        },
        {
            "product_type": "Product",
            "name": "A4 Copier Paper Ream",
            "category": "Stationery",
            "purchase_price": 750,
            "selling_price": 1050,
            "quantity": 60,
            "minimum_stock": 15,
        },
    ]
    for sample in samples:
        manager.add_product(sample)
