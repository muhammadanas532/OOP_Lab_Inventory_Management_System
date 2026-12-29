import os
import tempfile
import unittest

from shared.http_utils import AppError
from shared.registry import AppRegistry
from shared.storage import JsonStore
from Member_1_Product_Inventory.module import register as register_m1
from Member_1_Product_Inventory.backend.models import (
    Product,
    PerishableProduct,
    ElectronicProduct,
    TrackedProduct,
)


class TestInventoryModule(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.store_path = os.path.join(self.tmp_dir.name, "store.json")
        self.store = JsonStore(self.store_path)
        self.registry = AppRegistry(self.tmp_dir.name, self.store)
        register_m1(self.registry)
        self.manager = self.registry.get_service("inventory")

    def tearDown(self):
        self.tmp_dir.cleanup()

    def test_add_update_search_delete(self):
        p = self.manager.add_product({
            "product_type": "ElectronicProduct",
            "name": "Monitor",
            "category": "Electronics",
            "purchase_price": 20000,
            "selling_price": 26000,
            "quantity": 10,
            "minimum_stock": 3,
            "warranty_months": 18,
        })
        self.assertIsInstance(p, ElectronicProduct)
        self.assertEqual(self.manager.search_product_by_id(p.product_id).name, "Monitor")
        self.assertEqual(len(self.manager.search_product_by_name("moni")), 1)
        self.manager.update_product(p.product_id, {"selling_price": 27500})
        self.assertEqual(self.manager.search_product_by_id(p.product_id).selling_price, 27500.0)
        self.manager.delete_product(p.product_id)
        self.assertIsNone(self.manager.search_product_by_id(p.product_id))

    def test_validation_and_duplicate_id(self):
        with self.assertRaises(AppError):
            self.manager.add_product({
                "name": "Bad Price",
                "category": "Electronics",
                "purchase_price": -10,
                "selling_price": 100,
                "quantity": 5,
                "minimum_stock": 1,
            })
        p = self.manager.add_product({
            "product_id": "P999",
            "name": "Cable",
            "category": "Accessories",
            "purchase_price": 100,
            "selling_price": 200,
            "quantity": 5,
            "minimum_stock": 5,
        })
        with self.assertRaises(AppError):
            self.manager.add_product({
                "product_id": p.product_id,
                "name": "Duplicate",
                "category": "Accessories",
                "purchase_price": 100,
                "selling_price": 200,
                "quantity": 5,
                "minimum_stock": 1,
            })

    def test_stock_and_low_stock_alert(self):
        p = self.manager.add_product({
            "product_type": "PerishableProduct",
            "name": "Coffee Beans",
            "category": "Groceries",
            "purchase_price": 1000,
            "selling_price": 1500,
            "quantity": 5,
            "minimum_stock": 5,
            "expiry_date": "2027-06-01",
        })
        self.assertTrue(p.is_low_stock())
        self.assertEqual(len(self.manager.low_stock_alerts()), 1)
        self.manager.stock_in(p.product_id, 10)
        self.assertEqual(p.quantity, 15)
        self.assertFalse(p.is_low_stock())
        with self.assertRaises(AppError):
            self.manager.stock_out(p.product_id, 50)
        self.assertEqual(p.quantity, 15)

    def test_polymorphism_mro_and_reload(self):
        self.manager.add_product({
            "product_type": "TrackedProduct",
            "name": "Laptop Stand",
            "category": "Accessories",
            "purchase_price": 2000,
            "selling_price": 3000,
            "quantity": 4,
            "minimum_stock": 2,
            "sku": "STD-01",
            "discount_percent": 10,
        })
        self.manager.add_product({
            "product_type": "PerishableProduct",
            "name": "Milk Box",
            "category": "Groceries",
            "purchase_price": 200,
            "selling_price": 300,
            "quantity": 10,
            "minimum_stock": 3,
            "expiry_date": "2027-02-01",
        })
        tracked = self.manager.products[0]
        self.assertEqual(tracked.calculate_value(), round(3000 * 0.9 * 4, 2))
        mro_names = [c.__name__ for c in TrackedProduct.mro()]
        self.assertLess(mro_names.index("Product"), mro_names.index("BaseEntity"))

        reloaded_store = JsonStore(self.store_path)
        reloaded_registry = AppRegistry(self.tmp_dir.name, reloaded_store)
        register_m1(reloaded_registry)
        reloaded_mgr = reloaded_registry.get_service("inventory")
        self.assertIsInstance(reloaded_mgr.products[0], TrackedProduct)
        self.assertIsInstance(reloaded_mgr.products[1], PerishableProduct)


if __name__ == "__main__":
    unittest.main()
