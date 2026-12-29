# Member 2 — Supplier & Purchase Management

## Module Features
- Supplier directory with specialties linked to product categories
- Full CRUD (Add, View, Search, Update, Delete with linked-order guard)
- Local, International, and Verified International supplier types
- Purchase order creation with polymorphic shipping, tax calculation, and status workflow (`Pending -> Received | Cancelled`)
- Automatic stock replenishment via the shared registry when receiving an order
- Supplier performance summary (orders, units supplied, total spend, sample shipping fee)

## File Guide
- `module.py`: Registers routes, pages, console menu, seed hook, delete guard, service, and MRO classes.
- `backend/models.py`: `Supplier`, `LocalSupplier`, `InternationalSupplier`, `AuditMixin`, `VerifiedInternationalSupplier`, `TaxableMixin`, `PurchaseOrder`.
- `backend/manager.py`: `SupplierManager` (lists, CRUD, order lifecycle, replenishment, performance).
- `backend/api.py`: JSON REST endpoints.
- `backend/console.py`: Interactive console menu.
- `backend/seed.py`: Independent supplier & purchase order seed loader.
- `frontend/suppliers.html/js`: Supplier directory page.
- `frontend/purchase_orders.html/js`: Purchase order creation & workflow page.
- `frontend/performance.html/js`: Supplier performance summary page.
- `tests/test_suppliers.py`: Unit tests using temporary storage.

## API Routes
- `GET /api/suppliers` (`q`, `specialty`, `type`, `sort`, `order`)
- `GET /api/suppliers/meta`
- `GET /api/suppliers/performance`
- `GET /api/suppliers/<supplier_id>`
- `POST /api/suppliers`
- `PUT /api/suppliers/<supplier_id>`
- `DELETE /api/suppliers/<supplier_id>`
- `GET /api/purchase-orders` (`q`, `status`, `supplier_id`, `sort`, `order`)
- `POST /api/purchase-orders`
- `POST /api/purchase-orders/<order_id>/receive`
- `POST /api/purchase-orders/<order_id>/cancel`

## OOP Concepts Used
| Concept | Where |
|---|---|
| Encapsulation (`__attr` + `@property`) | `backend/models.py` (email, rates, cost, status transitions) |
| Single Inheritance | `Supplier(BaseEntity)` |
| Hierarchical Inheritance | `LocalSupplier(Supplier)`, `InternationalSupplier(Supplier)` |
| Multiple Inheritance | `PurchaseOrder(Transaction, TaxableMixin)` |
| Hybrid Inheritance | `VerifiedInternationalSupplier(InternationalSupplier, AuditMixin)` |
| Polymorphism | `calculate_shipping_fee()` overridden on every supplier type |
| `lambda` + `sorted()`/`filter()`/`map()` | `backend/manager.py` (filtering, sorting, total spend) |

## Viva Questions & Short Answers
1. **How does `calculate_shipping_fee()` show polymorphism?** `LocalSupplier` charges Rs. 500 (free over Rs. 25,000), `InternationalSupplier` charges Rs. 2,500 + customs, and `VerifiedInternationalSupplier` applies a 15% discount.
2. **Why can't a received or cancelled order be modified again?** `mark_received()` and `mark_cancelled()` check `if self.status != "Pending": raise ValueError(...)`.
3. **How does receiving an order avoid importing Member 1?** It calls `registry.require_service("inventory").stock_in(...)` through `shared/registry.py`.
4. **What happens if Member 1 is removed when trying to receive an order?** It returns a readable error stating that receiving requires the Inventory module instead of crashing.
5. **Why is `PurchaseOrder` multiple inheritance?** It inherits transaction identity/status from `Transaction` and tax calculation from `TaxableMixin`.
6. **How is supplier deletion protected?** `delete_supplier()` checks if any `PurchaseOrder` references `supplier_id` and raises a 409 error.
7. **Why does `VerifiedInternationalSupplier` use `super().__init__(**kwargs)`?** So `InternationalSupplier`, `Supplier`, `BaseEntity`, and `AuditMixin` are each initialized exactly once in MRO order.
8. **How is total spend calculated?** `get_performance_summary()` filters `Received` orders and uses `sum(map(lambda o: o.calculate_order_total(), received_orders))`.
