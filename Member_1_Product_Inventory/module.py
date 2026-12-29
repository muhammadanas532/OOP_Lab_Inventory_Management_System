import os

from .backend.api import register_routes
from .backend.console import run_console_menu
from .backend.manager import InventoryManager
from .backend.models import Product, PerishableProduct, ElectronicProduct, TrackedProduct, DiscountableMixin
from .backend.seed import seed_products


def register(registry):
    module_dir = os.path.dirname(os.path.abspath(__file__))
    frontend_dir = os.path.join(module_dir, "frontend")

    manager = InventoryManager(registry)
    registry.register_module("inventory", "Product & Inventory Management", "Member 1")
    registry.register_service("inventory", manager)
    registry.register_mro_classes(
        "Member 1: Product & Inventory",
        [Product, PerishableProduct, ElectronicProduct, TrackedProduct, DiscountableMixin, InventoryManager],
    )

    register_routes(registry, manager)

    registry.register_page(
        page_id="m1-products",
        title="Products",
        url_path="/inventory/products",
        group="Product & Inventory",
        order=10,
        html_file=os.path.join(frontend_dir, "products.html"),
        js_file=os.path.join(frontend_dir, "products.js"),
    )
    registry.register_page(
        page_id="m1-stock",
        title="Stock & Alerts",
        url_path="/inventory/stock",
        group="Product & Inventory",
        order=11,
        html_file=os.path.join(frontend_dir, "stock.html"),
        js_file=os.path.join(frontend_dir, "stock.js"),
    )
    registry.register_page(
        page_id="m1-valuation",
        title="Inventory Valuation",
        url_path="/inventory/valuation",
        group="Product & Inventory",
        order=12,
        html_file=os.path.join(frontend_dir, "valuation.html"),
        js_file=os.path.join(frontend_dir, "valuation.js"),
    )

    registry.register_console_menu(
        order=1,
        label="Product & Inventory Management (Member 1)",
        runner=lambda: run_console_menu(registry, manager),
    )
    registry.register_seed_hook(order=1, key="inventory", hook=seed_products)
