from shared.base import PrintableMixin, SearchableMixin, summary_report
from shared.console_utils import build_stock_bar
from shared.http_utils import AppError

from .models import CATEGORIES, PRODUCT_TYPES, Product, PerishableProduct, ElectronicProduct, TrackedProduct


class InventoryManager(PrintableMixin, SearchableMixin):
    """Manages products using multiple inheritance (PrintableMixin + SearchableMixin)."""

    MODULE_KEY = "inventory"

    def __init__(self, registry):
        self.registry = registry
        self.store = registry.store
        self.products = []
        for cls in PRODUCT_TYPES.values():
            self.store.register_class(cls)
        self._load()

    def _load(self):
        raw = self.store.get_module_data(self.MODULE_KEY, {"products": []})
        items = []
        for record in raw.get("products", []):
            items.append(self.store.instantiate(record))
        self.products = items
        self.store.sync_counter("P", [p.product_id for p in self.products])

    def _save(self):
        self.store.set_module_data(
            self.MODULE_KEY,
            {"products": [product.to_dict() for product in self.products]},
        )

    def clear(self):
        self.products = []
        self._save()

    def next_product_id(self):
        return self.store.next_id("P", start=101, width=3)

    def _build_product(self, data, product_id):
        product_type = data.get("product_type") or data.get("__type__") or "Product"
        if product_type not in PRODUCT_TYPES:
            raise AppError(f"Unknown product type: {product_type}", 400)
        try:
            common = {
                "product_id": product_id,
                "name": data.get("name", ""),
                "category": data.get("category", ""),
                "purchase_price": data.get("purchase_price", 0),
                "selling_price": data.get("selling_price", 0),
                "quantity": data.get("quantity", 0),
                "minimum_stock": data.get("minimum_stock", 0),
            }
            if product_type == "PerishableProduct":
                return PerishableProduct(**common, expiry_date=data.get("expiry_date", ""))
            if product_type == "ElectronicProduct":
                return ElectronicProduct(**common, warranty_months=data.get("warranty_months", 12))
            if product_type == "TrackedProduct":
                return TrackedProduct(
                    **common,
                    sku=data.get("sku", ""),
                    discount_percent=data.get("discount_percent", 0),
                )
            return Product(**common)
        except (ValueError, TypeError) as exc:
            raise AppError(str(exc), 400) from exc

    def add_product(self, product_or_data):
        if isinstance(product_or_data, dict):
            pid = str(product_or_data.get("product_id", "")).strip() or self.next_product_id()
            if self.search_product_by_id(pid) is not None:
                raise AppError(f"Product ID {pid} already exists.", 409)
            product = self._build_product(product_or_data, pid)
        else:
            product = product_or_data
            if self.search_product_by_id(product.product_id) is not None:
                raise AppError(f"Product ID {product.product_id} already exists.", 409)
            self.store.sync_counter("P", [product.product_id])
        self.products.append(product)
        self._save()
        return product

    def view_all_products(self, query="", category="", low_stock_only=False, sort_by="product_id", order="asc"):
        results = list(self.products)
        if query:
            needle = query.strip().lower()
            results = list(
                filter(
                    lambda p: needle in p.product_id.lower() or needle in p.name.lower() or needle in p.category.lower(),
                    results,
                )
            )
        if category and category != "All":
            results = list(filter(lambda p: p.category == category, results))
        if low_stock_only:
            results = list(filter(lambda p: p.is_low_stock(), results))

        sort_map = {
            "product_id": lambda p: p.product_id,
            "name": lambda p: p.name.lower(),
            "category": lambda p: p.category.lower(),
            "purchase_price": lambda p: p.purchase_price,
            "selling_price": lambda p: p.selling_price,
            "quantity": lambda p: p.quantity,
            "value": lambda p: p.calculate_value(),
        }
        key_fn = sort_map.get(sort_by, sort_map["product_id"])
        results = sorted(results, key=key_fn, reverse=(order == "desc"))
        return results

    def search_product_by_id(self, product_id):
        needle = str(product_id).strip().lower()
        for product in self.products:
            if product.product_id.lower() == needle:
                return product
        return None

    def search_product_by_name(self, name_query):
        return self.search_by_attr(self.products, "name", name_query)

    def update_product(self, product_id, updates):
        product = self.search_product_by_id(product_id)
        if product is None:
            raise AppError(f"Product {product_id} not found.", 404)
        try:
            if "name" in updates and updates["name"] is not None:
                product.name = updates["name"]
            if "category" in updates and updates["category"] is not None:
                product.category = updates["category"]
            if "purchase_price" in updates and updates["purchase_price"] is not None:
                product.purchase_price = updates["purchase_price"]
            if "selling_price" in updates and updates["selling_price"] is not None:
                product.selling_price = updates["selling_price"]
            if "quantity" in updates and updates["quantity"] is not None:
                product.quantity = updates["quantity"]
            if "minimum_stock" in updates and updates["minimum_stock"] is not None:
                product.minimum_stock = updates["minimum_stock"]
            if isinstance(product, PerishableProduct) and "expiry_date" in updates:
                product.expiry_date = updates["expiry_date"]
            if isinstance(product, ElectronicProduct) and "warranty_months" in updates:
                product.warranty_months = updates["warranty_months"]
            if isinstance(product, TrackedProduct):
                if "sku" in updates:
                    product.sku = updates["sku"]
                if "discount_percent" in updates:
                    product.discount_percent = updates["discount_percent"]
        except (ValueError, TypeError) as exc:
            raise AppError(str(exc), 400) from exc
        self._save()
        return product

    def delete_product(self, product_id):
        product = self.search_product_by_id(product_id)
        if product is None:
            raise AppError(f"Product {product_id} not found.", 404)
        allowed, reason = self.registry.check_delete_allowed("product", product.product_id)
        if not allowed:
            raise AppError(reason, 409)
        self.products.remove(product)
        self._save()
        return product

    def stock_in(self, product_id, amount):
        product = self.search_product_by_id(product_id)
        if product is None:
            raise AppError(f"Product {product_id} not found.", 404)
        try:
            qty = int(amount)
        except (ValueError, TypeError) as exc:
            raise AppError("Stock amount must be a whole number.", 400) from exc
        if qty <= 0:
            raise AppError("Stock-in amount must be greater than zero.", 400)
        product.quantity = product.quantity + qty
        self._save()
        return product

    def stock_out(self, product_id, amount):
        product = self.search_product_by_id(product_id)
        if product is None:
            raise AppError(f"Product {product_id} not found.", 404)
        try:
            qty = int(amount)
        except (ValueError, TypeError) as exc:
            raise AppError("Stock amount must be a whole number.", 400) from exc
        if qty <= 0:
            raise AppError("Stock-out amount must be greater than zero.", 400)
        if qty > product.quantity:
            raise AppError(
                f"Insufficient stock for {product.name}. Available: {product.quantity}, requested: {qty}.",
                400,
            )
        product.quantity = product.quantity - qty
        self._save()
        return product

    def low_stock_alerts(self):
        return self.filter_items(self.products, lambda p: p.is_low_stock())

    def apply_bulk_price_adjustment(self, category, percent):
        try:
            pct = float(percent)
        except (ValueError, TypeError) as exc:
            raise AppError("Percentage must be a valid number.", 400) from exc
        if pct < -90 or pct > 200:
            raise AppError("Percentage adjustment must be between -90% and 200%.", 400)
        targets = self.products if (not category or category == "All") else list(
            filter(lambda p: p.category == category, self.products)
        )
        # Use map() with lambda to compute adjusted selling prices.
        updated_prices = list(
            map(lambda p: (p, round(max(0.0, p.selling_price * (1 + pct / 100.0)), 2)), targets)
        )
        for product, new_price in updated_prices:
            product.selling_price = new_price
        self._save()
        return len(updated_prices)

    def total_inventory_valuation(self):
        purchase_values = list(map(lambda p: p.purchase_price * p.quantity, self.products))
        retail_values = list(map(lambda p: p.selling_price * p.quantity, self.products))
        poly_values = list(map(lambda p: p.calculate_value(), self.products))

        total_cost = round(sum(purchase_values), 2)
        total_retail = round(sum(retail_values), 2)
        total_poly = round(sum(poly_values), 2)
        potential_profit = round(total_retail - total_cost, 2)

        by_category = {}
        for cat in CATEGORIES:
            cat_items = list(filter(lambda p: p.category == cat, self.products))
            if cat_items:
                by_category[cat] = {
                    "count": len(cat_items),
                    "units": sum(map(lambda p: p.quantity, cat_items)),
                    "cost_value": round(sum(map(lambda p: p.purchase_price * p.quantity, cat_items)), 2),
                    "retail_value": round(sum(map(lambda p: p.selling_price * p.quantity, cat_items)), 2),
                }

        items = [
            {
                "product_id": p.product_id,
                "name": p.name,
                "category": p.category,
                "type": p.__class__.__name__,
                "quantity": p.quantity,
                "purchase_price": p.purchase_price,
                "selling_price": p.selling_price,
                "cost_value": round(p.purchase_price * p.quantity, 2),
                "retail_value": round(p.selling_price * p.quantity, 2),
                "polymorphic_value": p.calculate_value(),
                "potential_profit": round((p.selling_price - p.purchase_price) * p.quantity, 2),
            }
            for p in sorted(self.products, key=lambda item: item.calculate_value(), reverse=True)
        ]

        return {
            "total_products": len(self.products),
            "total_units": sum(map(lambda p: p.quantity, self.products)),
            "low_stock_count": len(self.low_stock_alerts()),
            "total_cost_value": total_cost,
            "total_retail_value": total_retail,
            "total_polymorphic_value": total_poly,
            "potential_profit": potential_profit,
            "by_category": by_category,
            "items": items,
        }

    def format_stock_bars(self):
        lines = []
        for product in self.products:
            bar = build_stock_bar(product.quantity, product.minimum_stock, width=18)
            flag = "LOW" if product.is_low_stock() else "OK"
            lines.append(f"{product.product_id:<6} {product.name:<22} {bar} {product.quantity:>4}/{product.minimum_stock:<3} [{flag}]")
        return self.format_box("VISUAL STOCK LEVELS", lines, width=64)

    def get_summary_lines(self):
        return summary_report(self.products)
