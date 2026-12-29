from shared.http_utils import AppError

from .models import (
    SUPPLIER_TYPES,
    Supplier,
    LocalSupplier,
    InternationalSupplier,
    VerifiedInternationalSupplier,
    PurchaseOrder,
)


class SupplierManager:
    """Manages suppliers and purchase orders using list-based storage."""

    MODULE_KEY = "suppliers"

    def __init__(self, registry):
        self.registry = registry
        self.store = registry.store
        self.suppliers = []
        self.purchase_orders = []
        for cls in SUPPLIER_TYPES.values():
            self.store.register_class(cls)
        self.store.register_class(PurchaseOrder)
        self._load()

    def _load(self):
        raw = self.store.get_module_data(self.MODULE_KEY, {"suppliers": [], "purchase_orders": []})
        self.suppliers = [self.store.instantiate(item) for item in raw.get("suppliers", [])]
        self.purchase_orders = [self.store.instantiate(item) for item in raw.get("purchase_orders", [])]
        self.store.sync_counter("S", [s.supplier_id for s in self.suppliers])
        self.store.sync_counter("PO", [o.order_id for o in self.purchase_orders])

    def _save(self):
        self.store.set_module_data(
            self.MODULE_KEY,
            {
                "suppliers": [s.to_dict() for s in self.suppliers],
                "purchase_orders": [o.to_dict() for o in self.purchase_orders],
            },
        )

    def clear(self):
        self.suppliers = []
        self.purchase_orders = []
        self._save()

    def _build_supplier(self, data, supplier_id):
        stype = data.get("supplier_type") or data.get("__type__") or "Supplier"
        if stype not in SUPPLIER_TYPES:
            raise AppError(f"Unknown supplier type: {stype}", 400)
        try:
            common = {
                "supplier_id": supplier_id,
                "name": data.get("name", ""),
                "phone": data.get("phone", ""),
                "email": data.get("email", ""),
                "address": data.get("address", ""),
                "specialty": data.get("specialty", "Electronics"),
            }
            if stype == "LocalSupplier":
                return LocalSupplier(**common, city=data.get("city", "Lahore"))
            if stype == "InternationalSupplier":
                return InternationalSupplier(
                    **common,
                    country=data.get("country", "China"),
                    customs_rate=data.get("customs_rate", 8.0),
                )
            if stype == "VerifiedInternationalSupplier":
                return VerifiedInternationalSupplier(
                    **common,
                    country=data.get("country", "Germany"),
                    customs_rate=data.get("customs_rate", 6.0),
                    verified_by=data.get("verified_by", "Compliance Team"),
                    audit_note=data.get("audit_note", "ISO Checked"),
                )
            return Supplier(**common)
        except (ValueError, TypeError) as exc:
            raise AppError(str(exc), 400) from exc

    def add_supplier(self, supplier_or_data):
        if isinstance(supplier_or_data, dict):
            sid = str(supplier_or_data.get("supplier_id", "")).strip() or self.store.next_id("S", start=201, width=3)
            if self.search_supplier_by_id(sid) is not None:
                raise AppError(f"Supplier ID {sid} already exists.", 409)
            supplier = self._build_supplier(supplier_or_data, sid)
        else:
            supplier = supplier_or_data
            if self.search_supplier_by_id(supplier.supplier_id) is not None:
                raise AppError(f"Supplier ID {supplier.supplier_id} already exists.", 409)
            self.store.sync_counter("S", [supplier.supplier_id])
        self.suppliers.append(supplier)
        self._save()
        return supplier

    def view_all_suppliers(self, query="", specialty="", supplier_type="", sort_by="supplier_id", order="asc"):
        results = list(self.suppliers)
        if query:
            needle = query.strip().lower()
            results = list(
                filter(
                    lambda s: needle in s.supplier_id.lower()
                    or needle in s.name.lower()
                    or needle in s.address.lower()
                    or needle in s.email.lower(),
                    results,
                )
            )
        if specialty and specialty != "All":
            results = list(filter(lambda s: s.specialty == specialty, results))
        if supplier_type and supplier_type != "All":
            results = list(filter(lambda s: s.__class__.__name__ == supplier_type, results))

        sort_map = {
            "supplier_id": lambda s: s.supplier_id,
            "name": lambda s: s.name.lower(),
            "specialty": lambda s: s.specialty.lower(),
            "address": lambda s: s.address.lower(),
        }
        key_fn = sort_map.get(sort_by, sort_map["supplier_id"])
        return sorted(results, key=key_fn, reverse=(order == "desc"))

    def search_supplier_by_id(self, supplier_id):
        needle = str(supplier_id).strip().lower()
        for supplier in self.suppliers:
            if supplier.supplier_id.lower() == needle:
                return supplier
        return None

    def search_supplier_by_name(self, name_query):
        needle = str(name_query).strip().lower()
        return list(filter(lambda s: needle in s.name.lower(), self.suppliers))

    def update_supplier(self, supplier_id, updates):
        supplier = self.search_supplier_by_id(supplier_id)
        if supplier is None:
            raise AppError(f"Supplier {supplier_id} not found.", 404)
        try:
            for field in ("name", "phone", "email", "address", "specialty"):
                if field in updates and updates[field] is not None:
                    setattr(supplier, field, updates[field])
            if isinstance(supplier, LocalSupplier) and "city" in updates:
                supplier.city = updates["city"]
            if isinstance(supplier, InternationalSupplier):
                if "country" in updates:
                    supplier.country = updates["country"]
                if "customs_rate" in updates:
                    supplier.customs_rate = updates["customs_rate"]
            if isinstance(supplier, VerifiedInternationalSupplier):
                if "verified_by" in updates:
                    supplier.verified_by = updates["verified_by"]
                if "audit_note" in updates:
                    supplier.audit_note = updates["audit_note"]
        except (ValueError, TypeError) as exc:
            raise AppError(str(exc), 400) from exc
        self._save()
        return supplier

    def delete_supplier(self, supplier_id):
        supplier = self.search_supplier_by_id(supplier_id)
        if supplier is None:
            raise AppError(f"Supplier {supplier_id} not found.", 404)
        linked = [o for o in self.purchase_orders if o.supplier_id == supplier.supplier_id]
        if linked:
            raise AppError(
                f"Cannot delete supplier {supplier.supplier_id}: {len(linked)} purchase order(s) are linked to this supplier.",
                409,
            )
        allowed, reason = self.registry.check_delete_allowed("supplier", supplier.supplier_id)
        if not allowed:
            raise AppError(reason, 409)
        self.suppliers.remove(supplier)
        self._save()
        return supplier

    def has_orders_for_product(self, product_id):
        linked = [o for o in self.purchase_orders if o.product_id == product_id]
        if linked:
            return True, f"Cannot delete product {product_id}: {len(linked)} purchase order(s) reference it."
        return False, ""

    def search_order_by_id(self, order_id):
        needle = str(order_id).strip().lower()
        for order in self.purchase_orders:
            if order.order_id.lower() == needle:
                return order
        return None

    def create_purchase_order(self, data):
        supplier_id = str(data.get("supplier_id", "")).strip()
        supplier = self.search_supplier_by_id(supplier_id)
        if supplier is None:
            raise AppError(f"Supplier {supplier_id} not found.", 404)

        product_id = str(data.get("product_id", "")).strip()
        if not product_id:
            raise AppError("Product ID is required.", 400)

        inventory = self.registry.get_service("inventory")
        product_name = data.get("product_name", product_id)
        if inventory is not None:
            product = inventory.search_product_by_id(product_id)
            if product is None:
                raise AppError(f"Product {product_id} not found in inventory.", 404)
            product_name = product.name

        try:
            qty = int(data.get("quantity", 0))
            unit_cost = float(data.get("unit_cost", 0))
            tax_rate = float(data.get("tax_rate", 5.0))
        except (ValueError, TypeError) as exc:
            raise AppError("Quantity, unit cost, and tax rate must be valid numbers.", 400) from exc

        if qty <= 0:
            raise AppError("Order quantity must be greater than zero.", 400)
        if unit_cost < 0:
            raise AppError("Unit cost cannot be negative.", 400)

        # Polymorphic shipping fee depends on supplier subclass.
        subtotal = qty * unit_cost
        shipping_fee = supplier.calculate_shipping_fee(subtotal)
        order_id = str(data.get("order_id", "")).strip() or self.store.next_id("PO", start=101, width=3)
        if self.search_order_by_id(order_id) is not None:
            raise AppError(f"Order ID {order_id} already exists.", 409)

        try:
            order = PurchaseOrder(
                order_id=order_id,
                supplier_id=supplier.supplier_id,
                product_id=product_id,
                quantity=qty,
                unit_cost=unit_cost,
                shipping_fee=shipping_fee,
                tax_rate=tax_rate,
                status="Pending",
                product_name=product_name,
            )
        except (ValueError, TypeError) as exc:
            raise AppError(str(exc), 400) from exc

        self.purchase_orders.append(order)
        self._save()
        return order

    def stock_replenishment(self, order_id):
        order = self.search_order_by_id(order_id)
        if order is None:
            raise AppError(f"Purchase order {order_id} not found.", 404)
        if order.status != "Pending":
            raise AppError(f"Purchase order {order_id} is already {order.status} and cannot be received again.", 409)

        inventory = self.registry.require_service("inventory", "Receiving a purchase order")
        inventory.stock_in(order.product_id, order.quantity)
        order.mark_received()
        self._save()
        return order

    def receive_purchase_order(self, order_id):
        return self.stock_replenishment(order_id)

    def cancel_purchase_order(self, order_id):
        order = self.search_order_by_id(order_id)
        if order is None:
            raise AppError(f"Purchase order {order_id} not found.", 404)
        try:
            order.mark_cancelled()
        except ValueError as exc:
            raise AppError(str(exc), 409) from exc
        self._save()
        return order

    def view_purchase_orders(self, query="", status="", supplier_id="", sort_by="order_id", order="desc"):
        results = list(self.purchase_orders)
        if query:
            needle = query.strip().lower()
            results = list(
                filter(
                    lambda o: needle in o.order_id.lower()
                    or needle in o.product_id.lower()
                    or needle in o.product_name.lower()
                    or needle in o.supplier_id.lower(),
                    results,
                )
            )
        if status and status != "All":
            results = list(filter(lambda o: o.status == status, results))
        if supplier_id and supplier_id != "All":
            results = list(filter(lambda o: o.supplier_id == supplier_id, results))

        sort_map = {
            "order_id": lambda o: o.order_id,
            "total_cost": lambda o: o.calculate_order_total(),
            "quantity": lambda o: o.quantity,
            "status": lambda o: o.status,
        }
        key_fn = sort_map.get(sort_by, sort_map["order_id"])
        return sorted(results, key=key_fn, reverse=(order == "desc"))

    def get_performance_summary(self):
        # Use map() + lambda to compute total spend across all purchase orders.
        received_orders = list(filter(lambda o: o.status == "Received", self.purchase_orders))
        pending_orders = list(filter(lambda o: o.status == "Pending", self.purchase_orders))
        cancelled_orders = list(filter(lambda o: o.status == "Cancelled", self.purchase_orders))
        total_spend = round(sum(map(lambda o: o.calculate_order_total(), received_orders)), 2)

        by_supplier = []
        for s in self.suppliers:
            s_orders = list(filter(lambda o: o.supplier_id == s.supplier_id, self.purchase_orders))
            s_received = list(filter(lambda o: o.status == "Received", s_orders))
            spend = round(sum(map(lambda o: o.calculate_order_total(), s_received)), 2)
            units = sum(map(lambda o: o.quantity, s_received))
            by_supplier.append({
                "supplier_id": s.supplier_id,
                "name": s.name,
                "type": s.__class__.__name__,
                "specialty": s.specialty,
                "total_orders": len(s_orders),
                "received_orders": len(s_received),
                "pending_orders": len(list(filter(lambda o: o.status == "Pending", s_orders))),
                "units_supplied": units,
                "total_spend": spend,
                "sample_shipping_fee": s.calculate_shipping_fee(10000),
            })

        by_supplier = sorted(by_supplier, key=lambda item: item["total_spend"], reverse=True)
        return {
            "total_suppliers": len(self.suppliers),
            "total_orders": len(self.purchase_orders),
            "received_orders": len(received_orders),
            "pending_orders": len(pending_orders),
            "cancelled_orders": len(cancelled_orders),
            "total_spend": total_spend,
            "by_supplier": by_supplier,
        }
