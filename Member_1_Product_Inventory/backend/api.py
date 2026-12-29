from shared.http_utils import read_json_body, send_json


def register_routes(registry, manager):
    def list_products(handler, params, query):
        q = query.get("q", [""])[0]
        category = query.get("category", [""])[0]
        low_stock = query.get("low_stock", [""])[0].lower() in ("1", "true", "yes")
        sort_by = query.get("sort", ["product_id"])[0]
        order = query.get("order", ["asc"])[0]
        items = manager.view_all_products(q, category, low_stock, sort_by, order)
        send_json(handler, {"products": [item.to_dict() for item in items]})

    def get_categories(handler, params, query):
        from .models import CATEGORIES, PRODUCT_TYPES
        send_json(handler, {"categories": CATEGORIES, "types": list(PRODUCT_TYPES.keys())})

    def get_low_stock(handler, params, query):
        items = manager.low_stock_alerts()
        send_json(handler, {
            "count": len(items),
            "products": [item.to_dict() for item in items],
            "ascii_chart": manager.format_stock_bars(),
        })

    def get_valuation(handler, params, query):
        send_json(handler, manager.total_inventory_valuation())

    def get_product(handler, params, query):
        item = manager.search_product_by_id(params["product_id"])
        if item is None:
            send_json(handler, {"error": f"Product {params['product_id']} not found."}, 404)
            return
        send_json(handler, item.to_dict())

    def create_product(handler, params, query):
        data = read_json_body(handler)
        product = manager.add_product(data)
        send_json(handler, product.to_dict(), 201)

    def update_product(handler, params, query):
        data = read_json_body(handler)
        product = manager.update_product(params["product_id"], data)
        send_json(handler, product.to_dict())

    def delete_product(handler, params, query):
        deleted = manager.delete_product(params["product_id"])
        send_json(handler, {"deleted": deleted.product_id, "name": deleted.name})

    def adjust_stock(handler, params, query):
        data = read_json_body(handler)
        action = str(data.get("action", "")).strip().lower()
        amount = data.get("amount")
        if action == "in":
            product = manager.stock_in(params["product_id"], amount)
        elif action == "out":
            product = manager.stock_out(params["product_id"], amount)
        else:
            send_json(handler, {"error": "Action must be 'in' or 'out'."}, 400)
            return
        send_json(handler, product.to_dict())

    def bulk_price(handler, params, query):
        data = read_json_body(handler)
        count = manager.apply_bulk_price_adjustment(data.get("category", "All"), data.get("percent", 0))
        send_json(handler, {"updated_count": count})

    registry.register_route("GET", r"/api/products", list_products)
    registry.register_route("GET", r"/api/products/categories", get_categories)
    registry.register_route("GET", r"/api/products/low-stock", get_low_stock)
    registry.register_route("GET", r"/api/products/valuation", get_valuation)
    registry.register_route("POST", r"/api/products/bulk-price", bulk_price)
    registry.register_route("GET", r"/api/products/(?P<product_id>[^/]+)", get_product)
    registry.register_route("POST", r"/api/products", create_product)
    registry.register_route("PUT", r"/api/products/(?P<product_id>[^/]+)", update_product)
    registry.register_route("DELETE", r"/api/products/(?P<product_id>[^/]+)", delete_product)
    registry.register_route("POST", r"/api/products/(?P<product_id>[^/]+)/stock", adjust_stock)
