import os

from .backend.api import register_routes
from .backend.console import run_console_menu
from .backend.manager import SupplierManager
from .backend.models import (
    Supplier,
    LocalSupplier,
    InternationalSupplier,
    AuditMixin,
    VerifiedInternationalSupplier,
    TaxableMixin,
    PurchaseOrder,
)
from .backend.seed import seed_suppliers


def register(registry):
    module_dir = os.path.dirname(os.path.abspath(__file__))
    frontend_dir = os.path.join(module_dir, "frontend")

    manager = SupplierManager(registry)
    registry.register_module("suppliers", "Supplier & Purchase Management", "Member 2")
    registry.register_service("suppliers", manager)
    registry.register_delete_guard("product", manager.has_orders_for_product)
    registry.register_mro_classes(
        "Member 2: Supplier & Purchase",
        [
            Supplier,
            LocalSupplier,
            InternationalSupplier,
            AuditMixin,
            VerifiedInternationalSupplier,
            TaxableMixin,
            PurchaseOrder,
        ],
    )

    register_routes(registry, manager)

    registry.register_page(
        page_id="m2-suppliers",
        title="Suppliers",
        url_path="/suppliers",
        group="Supplier & Purchase",
        order=20,
        html_file=os.path.join(frontend_dir, "suppliers.html"),
        js_file=os.path.join(frontend_dir, "suppliers.js"),
    )
    registry.register_page(
        page_id="m2-orders",
        title="Purchase Orders",
        url_path="/suppliers/orders",
        group="Supplier & Purchase",
        order=21,
        html_file=os.path.join(frontend_dir, "purchase_orders.html"),
        js_file=os.path.join(frontend_dir, "purchase_orders.js"),
    )
    registry.register_page(
        page_id="m2-performance",
        title="Supplier Performance",
        url_path="/suppliers/performance",
        group="Supplier & Purchase",
        order=22,
        html_file=os.path.join(frontend_dir, "performance.html"),
        js_file=os.path.join(frontend_dir, "performance.js"),
    )

    registry.register_console_menu(
        order=2,
        label="Supplier & Purchase Management (Member 2)",
        runner=lambda: run_console_menu(registry, manager),
    )
    registry.register_seed_hook(order=2, key="suppliers", hook=seed_suppliers)
