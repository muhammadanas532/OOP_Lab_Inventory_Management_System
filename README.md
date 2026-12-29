# Smart Inventory Management System

A Python 3 OOP university group project for 3 members with a **console application**, **standard-library JSON REST API**, and **offline web frontend** — all powered by the same OOP classes and persistent `data/store.json`.

## How to Run on Windows

No pip packages or build steps are required (Python 3 standard library only).

### 1. Run the Console App
```powershell
python main.py
```

### 2. Run the Web App (Backend + Frontend)
```powershell
python server.py
```
Then open **http://127.0.0.1:8000** in your browser.
To use a different port:
```powershell
python server.py 8080
```

### 3. Run All Tests
```powershell
python -m unittest discover -s Member_1_Product_Inventory/tests -v
python -m unittest discover -s Member_2_Supplier_Purchase/tests -v
python -m unittest discover -s Member_3_Sales_Reporting/tests -v
python -m unittest discover -s tests -v
```

## Folder Structure & Ownership

```text
shared/                         # Shared base classes, atomic JSON store, registry, HTTP utils, web shell
Member_1_Product_Inventory/     # Member 1: Products, Stock & Low-Stock Alerts, Inventory Valuation
Member_2_Supplier_Purchase/     # Member 2: Suppliers, Purchase Orders, Supplier Performance
Member_3_Sales_Reporting/       # Member 3: Dashboard, Sales, Receipts, Reports
tests/                          # Full integration & branch-independence tests
main.py                         # Unified console application
server.py                       # Local HTTP server bound to 127.0.0.1
.gitignore                      # Excludes data/, __pycache__/, *.pyc, .venv/, .env, ~$*
```

### Shared Ownership Notes
In `shared/base.py`:
- `BaseEntity` — assigned to **Member 1** (Day 18)
- `PrintableMixin` — assigned to **Member 1** (Day 20)
- `SearchableMixin` — assigned to **Member 1** (Day 20)
- `summary_report()` — assigned to **Member 1** (Day 24)
- `Transaction` — assigned to **Member 3** (Day 18)

## Branch Independence
Each member folder contains a `module.py` that registers its service, API routes, web pages, console menu, seed hook, MRO classes, and delete guards with `shared/registry.py`. Modules **never import each other directly**. The app runs with any 1, 2, or all 3 member folders present.

## Class Diagram

```text
BaseEntity (shared/base.py)
├── Product (M1)
│   ├── PerishableProduct
│   ├── ElectronicProduct
│   └── TrackedProduct ◄── DiscountableMixin (hybrid)
└── Supplier (M2)
    ├── LocalSupplier
    └── InternationalSupplier
        └── VerifiedInternationalSupplier ◄── AuditMixin (hybrid)

Transaction (shared/base.py)
├── PurchaseOrder (M2) ◄── TaxableMixin (multiple)
└── Sale (M3)
    ├── CashSale
    ├── CardSale
    └── DetailedSalesReceipt ◄── PrintableMixin (hybrid)

InventoryManager (M1) ◄── PrintableMixin, SearchableMixin (multiple)
SalesReport (M3)      ◄── ReportBase, ExportableMixin (multiple)
```

## Notes
- Currency is formatted as **Rs.** with 2 decimals.
- Data is persisted atomically to `data/store.json` (excluded from Git via `.gitignore`).
- The root `product.py` file from the early Day 1 exercise was left untouched.
