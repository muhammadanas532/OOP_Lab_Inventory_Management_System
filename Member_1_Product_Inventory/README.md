# Member 1 — Product & Inventory Management

## Module Features
- Product categories (`Electronics`, `Furniture`, `Stationery`, `Groceries`, `Accessories`)
- Full CRUD (Add, View, Search by ID/name, Update, Delete with linked-record guard)
- Stock adjustments (`stock_in`, `stock_out`) with negative/insufficient-stock validation
- Low-stock alerts (`quantity <= minimum_stock`) and ASCII visual stock bars
- Multi-criteria search, filter, and sort (`lambda` + `sorted()`/`filter()`)
- Bulk price adjustment (`lambda` + `map()`) and total inventory valuation
- Polymorphic `summary_report()` and MRO inspection

## File Guide
- `module.py`: Registers routes, web pages, console menu, seed hook, service, and MRO classes.
- `backend/models.py`: `Product`, `PerishableProduct`, `ElectronicProduct`, `DiscountableMixin`, `TrackedProduct`.
- `backend/manager.py`: `InventoryManager` (list storage, CRUD, stock, alerts, valuation, ASCII bars).
- `backend/api.py`: JSON REST endpoints.
- `backend/console.py`: Interactive console menu.
- `backend/seed.py`: Independent sample product loader.
- `frontend/products.html/js`: Product catalog page.
- `frontend/stock.html/js`: Stock adjustment & low-stock alerts page.
- `frontend/valuation.html/js`: Valuation & bulk price adjustment page.
- `tests/test_inventory.py`: Unit tests using temporary storage.

## API Routes
- `GET /api/products` (`q`, `category`, `low_stock`, `sort`, `order`)
- `GET /api/products/categories`
- `GET /api/products/low-stock`
- `GET /api/products/valuation`
- `GET /api/products/<product_id>`
- `POST /api/products`
- `PUT /api/products/<product_id>`
- `DELETE /api/products/<product_id>`
- `POST /api/products/<product_id>/stock` (`action`: `in`|`out`, `amount`)
- `POST /api/products/bulk-price` (`category`, `percent`)

## OOP Concepts Used
| Concept | Where |
|---|---|
| Encapsulation (`__attr` + `@property`) | `backend/models.py` (`Product` prices, quantities, category) |
| Single Inheritance | `Product(BaseEntity)` |
| Hierarchical Inheritance | `PerishableProduct(Product)`, `ElectronicProduct(Product)` |
| Multiple Inheritance | `InventoryManager(PrintableMixin, SearchableMixin)` |
| Hybrid Inheritance | `TrackedProduct(Product, DiscountableMixin)` |
| Cooperative `super().__init__(**kwargs)` | `BaseEntity`, `Product`, `DiscountableMixin`, `TrackedProduct` |
| Polymorphism | `calculate_value()` and `display_details()` across all product classes |
| `lambda` + `sorted()`/`filter()`/`map()` | `backend/manager.py` |
| Pattern Printing (nested loops) | `PrintableMixin.format_box()` + `format_stock_bars()` |

## Viva Questions & Short Answers
1. **Why are `__purchase_price` and `__quantity` private?** To prevent negative or invalid values from bypassing `@property` validation.
2. **How do subclasses read private parent attributes?** Through the public properties (`self.purchase_price`, `self.quantity`), because Python name-mangles `__attr`.
3. **Why is `TrackedProduct` hybrid inheritance?** It combines single/hierarchical inheritance (`BaseEntity -> Product`) with a mixin (`DiscountableMixin`).
4. **How does `calculate_value()` demonstrate polymorphism?** `PerishableProduct` applies a 5% spoilage allowance, `TrackedProduct` uses its promotional selling price, while `Product` uses `purchase_price * quantity`.
5. **Why does `InventoryManager` use `lambda` with `sorted()`, `filter()`, and `map()`?** To sort by user-selected fields, filter low-stock/category items, and compute valuations/bulk price changes concisely.
6. **How is deleting a product in use prevented?** `delete_product()` calls `registry.check_delete_allowed("product", pid)`, which runs delete guards registered by other modules without importing them.
7. **What makes `TrackedProduct.__mro__` valid?** The subclass `Product` is listed before `BaseEntity` and cooperative `super().__init__(**kwargs)` initializes each parent once.
8. **How are subclasses restored from JSON?** Each record saves `__type__`, and `JsonStore.instantiate()` looks up the registered class and calls `from_dict()`.
