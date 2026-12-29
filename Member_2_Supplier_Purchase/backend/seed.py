def seed_suppliers(registry):
    manager = registry.get_service("suppliers")
    if manager is None or len(manager.suppliers) > 0:
        return

    samples = [
        {
            "supplier_type": "LocalSupplier",
            "name": "TechSource Pakistan",
            "phone": "0300-1112233",
            "email": "sales@techsource.pk",
            "address": "Hall Road, Lahore",
            "specialty": "Electronics",
            "city": "Lahore",
        },
        {
            "supplier_type": "LocalSupplier",
            "name": "ComfortWood Furniture",
            "phone": "0321-4445566",
            "email": "orders@comfortwood.pk",
            "address": "Korangi Industrial Area",
            "specialty": "Furniture",
            "city": "Karachi",
        },
        {
            "supplier_type": "InternationalSupplier",
            "name": "Shenzhen Link Exports",
            "phone": "+86-755-88221100",
            "email": "trade@szlink.cn",
            "address": "Futian District, Shenzhen",
            "specialty": "Accessories",
            "country": "China",
            "customs_rate": 8.0,
        },
        {
            "supplier_type": "VerifiedInternationalSupplier",
            "name": "Nordic Office Supply",
            "phone": "+49-30-99112233",
            "email": "export@nordicoffice.de",
            "address": "Mitte, Berlin",
            "specialty": "Stationery",
            "country": "Germany",
            "customs_rate": 6.0,
            "verified_by": "Quality Assurance",
            "audit_note": "ISO 9001 Verified",
        },
    ]

    created_suppliers = [manager.add_supplier(item) for item in samples]

    inventory = registry.get_service("inventory")
    if inventory is not None and len(inventory.products) >= 2:
        p1 = inventory.products[0]
        p2 = inventory.products[1]
        po1 = manager.create_purchase_order({
            "supplier_id": created_suppliers[0].supplier_id,
            "product_id": p1.product_id,
            "quantity": 10,
            "unit_cost": p1.purchase_price,
            "tax_rate": 5.0,
        })
        manager.receive_purchase_order(po1.order_id)
        manager.create_purchase_order({
            "supplier_id": created_suppliers[0].supplier_id,
            "product_id": p2.product_id,
            "quantity": 12,
            "unit_cost": p2.purchase_price,
            "tax_rate": 5.0,
        })
