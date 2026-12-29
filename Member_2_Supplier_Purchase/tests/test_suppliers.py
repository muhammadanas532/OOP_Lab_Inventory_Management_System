import os
import tempfile
import unittest

from shared.http_utils import AppError
from shared.registry import AppRegistry
from shared.storage import JsonStore
from Member_2_Supplier_Purchase.module import register as register_m2
from Member_2_Supplier_Purchase.backend.models import (
    LocalSupplier,
    InternationalSupplier,
    VerifiedInternationalSupplier,
    PurchaseOrder,
)


class TestSuppliersModule(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.store_path = os.path.join(self.tmp_dir.name, "store.json")
        self.store = JsonStore(self.store_path)
        self.registry = AppRegistry(self.tmp_dir.name, self.store)
        register_m2(self.registry)
        self.manager = self.registry.get_service("suppliers")

    def tearDown(self):
        self.tmp_dir.cleanup()

    def test_polymorphic_shipping_and_mro(self):
        local = self.manager.add_supplier({
            "supplier_type": "LocalSupplier",
            "name": "Local Tech",
            "phone": "0300-1234567",
            "email": "a@local.pk",
            "address": "Lahore",
            "specialty": "Electronics",
            "city": "Lahore",
        })
        intl = self.manager.add_supplier({
            "supplier_type": "InternationalSupplier",
            "name": "Global Exports",
            "phone": "+86-123456",
            "email": "g@global.cn",
            "address": "Shenzhen",
            "specialty": "Electronics",
            "country": "China",
            "customs_rate": 10,
        })
        verified = self.manager.add_supplier({
            "supplier_type": "VerifiedInternationalSupplier",
            "name": "Euro Supply",
            "phone": "+49-123456",
            "email": "e@euro.de",
            "address": "Berlin",
            "specialty": "Stationery",
            "country": "Germany",
            "customs_rate": 10,
        })
        self.assertEqual(local.calculate_shipping_fee(10000), 500.0)
        self.assertEqual(local.calculate_shipping_fee(30000), 0.0)
        self.assertEqual(intl.calculate_shipping_fee(10000), 3500.0)
        self.assertEqual(verified.calculate_shipping_fee(10000), round(3500.0 * 0.85, 2))
        mro_names = [c.__name__ for c in VerifiedInternationalSupplier.mro()]
        self.assertLess(mro_names.index("InternationalSupplier"), mro_names.index("Supplier"))
        self.assertLess(mro_names.index("Supplier"), mro_names.index("BaseEntity"))

    def test_order_lifecycle_and_delete_guard(self):
        sup = self.manager.add_supplier({
            "supplier_type": "LocalSupplier",
            "name": "Desk Co",
            "phone": "0321-5555555",
            "email": "desk@co.pk",
            "address": "Karachi",
            "specialty": "Furniture",
        })
        po = self.manager.create_purchase_order({
            "supplier_id": sup.supplier_id,
            "product_id": "P101",
            "quantity": 5,
            "unit_cost": 1000,
            "tax_rate": 5,
        })
        self.assertEqual(po.status, "Pending")
        self.assertEqual(po.calculate_order_total(), 5000 + 250 + 500)

        # Deleting a supplier with linked orders must be blocked.
        with self.assertRaises(AppError):
            self.manager.delete_supplier(sup.supplier_id)

        # Receiving without Inventory module must return a clear error.
        with self.assertRaises(AppError) as ctx:
            self.manager.receive_purchase_order(po.order_id)
        self.assertIn("Inventory", ctx.exception.message)

        # Cancel works once and cannot be changed again.
        self.manager.cancel_purchase_order(po.order_id)
        self.assertEqual(po.status, "Cancelled")
        with self.assertRaises(AppError):
            self.manager.cancel_purchase_order(po.order_id)


if __name__ == "__main__":
    unittest.main()
