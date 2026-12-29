import json
import os
import shutil
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.request import urlopen

from server import build_app, create_handler_class
from shared.http_utils import AppError


class TestFullIntegration(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.store_path = os.path.join(self.tmp_dir.name, "store.json")
        self.root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.registry = build_app(root_dir=self.root_dir, store_path=self.store_path)
        self.inv = self.registry.get_service("inventory")
        self.sup = self.registry.get_service("suppliers")
        self.sales = self.registry.get_service("sales")

    def tearDown(self):
        self.tmp_dir.cleanup()

    def test_day29_end_to_end_flow(self):
        # 1. Add product -> 2. Purchase order -> 3. Receive -> 4. Sell -> 5. Check alert, revenue, profit -> 6. Cancel sale -> 7. Check stock
        product = self.inv.add_product({
            "name": "Router AX",
            "category": "Electronics",
            "purchase_price": 5000,
            "selling_price": 7500,
            "quantity": 2,
            "minimum_stock": 4,
        })
        self.assertTrue(product.is_low_stock())

        supplier = self.sup.add_supplier({
            "supplier_type": "LocalSupplier",
            "name": "NetLink",
            "phone": "0300-9990001",
            "email": "orders@netlink.pk",
            "address": "Islamabad",
            "specialty": "Electronics",
        })
        po = self.sup.create_purchase_order({
            "supplier_id": supplier.supplier_id,
            "product_id": product.product_id,
            "quantity": 6,
            "unit_cost": 5000,
            "tax_rate": 5,
        })
        self.sup.receive_purchase_order(po.order_id)
        self.assertEqual(product.quantity, 8)
        self.assertFalse(product.is_low_stock())

        # Finished order cannot be received twice.
        with self.assertRaises(AppError):
            self.sup.receive_purchase_order(po.order_id)

        rev_before = self.sales.total_revenue()
        profit_before = self.sales.total_profit()

        sale = self.sales.record_sale({
            "product_id": product.product_id,
            "quantity_sold": 5,
            "sale_type": "CashSale",
            "discount_type": "percent",
            "discount_value": 10,
        })
        # Subtotal 37500 - 10% (3750) = 33750 revenue; cost = 25000; profit = 8750
        self.assertEqual(sale.calculate_revenue(), 33750.0)
        self.assertEqual(sale.calculate_profit(), 8750.0)
        self.assertEqual(product.quantity, 3)
        self.assertTrue(product.is_low_stock())
        self.assertEqual(self.sales.total_revenue(), round(rev_before + 33750.0, 2))
        self.assertEqual(self.sales.total_profit(), round(profit_before + 8750.0, 2))

        # Product with linked order/sale cannot be deleted.
        with self.assertRaises(AppError):
            self.inv.delete_product(product.product_id)

        # Cancel sale restores stock exactly once and reverses revenue/profit.
        self.sales.cancel_sale(sale.sale_id)
        self.assertEqual(product.quantity, 8)
        self.assertEqual(self.sales.total_revenue(), rev_before)
        self.assertEqual(self.sales.total_profit(), profit_before)

        # Verify persistence across full app reload.
        reloaded = build_app(root_dir=self.root_dir, store_path=self.store_path)
        reloaded_product = reloaded.get_service("inventory").search_product_by_id(product.product_id)
        self.assertEqual(reloaded_product.quantity, 8)

    def test_branch_independence_single_and_full_copies(self):
        combos = [
            ["Member_1_Product_Inventory"],
            ["Member_2_Supplier_Purchase"],
            ["Member_3_Sales_Reporting"],
            ["Member_1_Product_Inventory", "Member_2_Supplier_Purchase", "Member_3_Sales_Reporting"],
        ]
        for combo in combos:
            copy_dir = os.path.join(self.tmp_dir.name, "_".join(combo))
            os.makedirs(copy_dir, exist_ok=True)
            shutil.copytree(os.path.join(self.root_dir, "shared"), os.path.join(copy_dir, "shared"))
            for member_folder in combo:
                shutil.copytree(os.path.join(self.root_dir, member_folder), os.path.join(copy_dir, member_folder))
            store_file = os.path.join(copy_dir, "data", "store.json")
            reg = build_app(root_dir=copy_dir, store_path=store_file)
            self.assertEqual(len(reg.modules), len(combo))

            server = ThreadingHTTPServer(("127.0.0.1", 0), create_handler_class(reg))
            port = server.server_address[1]
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                with urlopen(f"http://127.0.0.1:{port}/api/system/modules") as resp:
                    payload = json.loads(resp.read().decode("utf-8"))
                    self.assertEqual(len(payload["modules"]), len(combo))
                with urlopen(f"http://127.0.0.1:{port}{reg.get_home_path()}") as resp:
                    self.assertEqual(resp.status, 200)
            finally:
                server.shutdown()
                server.server_close()


if __name__ == "__main__":
    unittest.main()
