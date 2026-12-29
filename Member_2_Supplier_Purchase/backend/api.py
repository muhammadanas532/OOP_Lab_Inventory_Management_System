from shared.http_utils import read_json_body, send_json

from .models import SUPPLIER_CATEGORIES, SUPPLIER_TYPES


def register_routes(registry, manager):
    def get_meta(handler, params, query):
        inventory = registry.get_service("inventory")
        products = []
        if inventory is not None:
            products = [
                {
                    "product_id": p.product_id,
                    "name": p.name,
                    "purchase_price": p.purchase_price,
                    "quantity": p.quantity,
                }
                for p in inventory.products
            ]
        send_json(handler, {
            "specialties": SUPPLIER_CATEGORIES,
            "supplier_types": list(SUPPLIER_TYPES.keys()),
            "has_inventory_module": inventory is not None,
            "products": products,
        })

    def list_suppliers(handler, params, query):
        items = manager.view_all_suppliers(
            query=query.get("q", [""])[0],
            specialty=query.get("specialty", [""])[0],
            supplier_type=query.get("type", [""])[0],
            sort_by=query.get("sort", ["supplier_id"])[0],
            order=query.get("order", ["asc"])[0],
        )
        send_json(handler, {"suppliers": [s.to_dict() for s in items]})

    def get_supplier(handler, params, query):
        supplier = manager.search_supplier_by_id(params["supplier_id"])
        if supplier is None:
            send_json(handler, {"error": f"Supplier {params['supplier_id']} not found."}, 404)
            return
        send_json(handler, supplier.to_dict())

    def create_supplier(handler, params, query):
        data = read_json_body(handler)
        supplier = manager.add_supplier(data)
        send_json(handler, supplier.to_dict(), 201)

    def update_supplier(handler, params, query):
        data = read_json_body(handler)
        supplier = manager.update_supplier(params["supplier_id"], data)
        send_json(handler, supplier.to_dict())

    def delete_supplier(handler, params, query):
        deleted = manager.delete_supplier(params["supplier_id"])
        send_json(handler, {"deleted": deleted.supplier_id, "name": deleted.name})

    def list_orders(handler, params, query):
        items = manager.view_purchase_orders(
            query=query.get("q", [""])[0],
            status=query.get("status", [""])[0],
            supplier_id=query.get("supplier_id", [""])[0],
            sort_by=query.get("sort", ["order_id"])[0],
            order=query.get("order", ["desc"])[0],
        )
        send_json(handler, {"orders": [o.to_dict() for o in items]})

    def create_order(handler, params, query):
        data = read_json_body(handler)
        order = manager.create_purchase_order(data)
        send_json(handler, order.to_dict(), 201)

    def receive_order(handler, params, query):
        order = manager.receive_purchase_order(params["order_id"])
        send_json(handler, order.to_dict())

    def cancel_order(handler, params, query):
        order = manager.cancel_purchase_order(params["order_id"])
        send_json(handler, order.to_dict())

    def get_performance(handler, params, query):
        send_json(handler, manager.get_performance_summary())

    registry.register_route("GET", r"/api/suppliers/meta", get_meta)
    registry.register_route("GET", r"/api/suppliers/performance", get_performance)
    registry.register_route("GET", r"/api/suppliers", list_suppliers)
    registry.register_route("GET", r"/api/suppliers/(?P<supplier_id>[^/]+)", get_supplier)
    registry.register_route("POST", r"/api/suppliers", create_supplier)
    registry.register_route("PUT", r"/api/suppliers/(?P<supplier_id>[^/]+)", update_supplier)
    registry.register_route("DELETE", r"/api/suppliers/(?P<supplier_id>[^/]+)", delete_supplier)
    registry.register_route("GET", r"/api/purchase-orders", list_orders)
    registry.register_route("POST", r"/api/purchase-orders", create_order)
    registry.register_route("POST", r"/api/purchase-orders/(?P<order_id>[^/]+)/receive", receive_order)
    registry.register_route("POST", r"/api/purchase-orders/(?P<order_id>[^/]+)/cancel", cancel_order)
