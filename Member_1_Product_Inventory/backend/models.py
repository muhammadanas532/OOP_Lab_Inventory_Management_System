from shared.base import BaseEntity

CATEGORIES = ["Electronics", "Furniture", "Stationery", "Groceries", "Accessories"]


class Product(BaseEntity):
    """Core product entity inheriting from BaseEntity (single inheritance)."""

    def __init__(
        self,
        product_id,
        name,
        category,
        purchase_price,
        selling_price,
        quantity,
        minimum_stock,
        created_date=None,
        **kwargs,
    ):
        super().__init__(entity_id=product_id, name=name, created_date=created_date, **kwargs)
        self.__category = "Accessories"
        self.__purchase_price = 0.0
        self.__selling_price = 0.0
        self.__quantity = 0
        self.__minimum_stock = 0

        self.category = category
        self.purchase_price = purchase_price
        self.selling_price = selling_price
        self.quantity = quantity
        self.minimum_stock = minimum_stock

    @property
    def product_id(self):
        return self.entity_id

    @product_id.setter
    def product_id(self, value):
        self.entity_id = value

    @property
    def category(self):
        return self.__category

    @category.setter
    def category(self, value):
        cleaned = str(value).strip()
        if cleaned not in CATEGORIES:
            raise ValueError(f"Invalid category '{cleaned}'. Choose from: {', '.join(CATEGORIES)}.")
        self.__category = cleaned

    @property
    def purchase_price(self):
        return self.__purchase_price

    @purchase_price.setter
    def purchase_price(self, value):
        amount = float(value)
        if amount < 0:
            raise ValueError("Purchase price cannot be negative.")
        self.__purchase_price = round(amount, 2)

    @property
    def selling_price(self):
        return self.__selling_price

    @selling_price.setter
    def selling_price(self, value):
        amount = float(value)
        if amount < 0:
            raise ValueError("Selling price cannot be negative.")
        self.__selling_price = round(amount, 2)

    @property
    def quantity(self):
        return self.__quantity

    @quantity.setter
    def quantity(self, value):
        qty = int(value)
        if qty < 0:
            raise ValueError("Quantity cannot be negative.")
        self.__quantity = qty

    @property
    def minimum_stock(self):
        return self.__minimum_stock

    @minimum_stock.setter
    def minimum_stock(self, value):
        qty = int(value)
        if qty < 0:
            raise ValueError("Minimum stock cannot be negative.")
        self.__minimum_stock = qty

    def is_low_stock(self):
        return self.quantity <= self.minimum_stock

    def calculate_value(self):
        return round(self.purchase_price * self.quantity, 2)

    def calculate_retail_value(self):
        return round(self.selling_price * self.quantity, 2)

    def display_product(self):
        return self.display_details()

    def display_details(self):
        status = "LOW STOCK" if self.is_low_stock() else "IN STOCK"
        return (
            f"[{self.product_id}] {self.name} ({self.category}) | "
            f"Cost: Rs. {self.purchase_price:.2f} | Sell: Rs. {self.selling_price:.2f} | "
            f"Qty: {self.quantity} (Min: {self.minimum_stock}) | {status}"
        )

    def to_dict(self):
        data = super().to_dict()
        data.update({
            "product_id": self.product_id,
            "category": self.category,
            "purchase_price": self.purchase_price,
            "selling_price": self.selling_price,
            "quantity": self.quantity,
            "minimum_stock": self.minimum_stock,
            "is_low_stock": self.is_low_stock(),
            "inventory_value": self.calculate_value(),
            "retail_value": self.calculate_retail_value(),
            "details": self.display_details(),
        })
        return data

    @classmethod
    def from_dict(cls, data):
        return cls(
            product_id=data["product_id"],
            name=data["name"],
            category=data["category"],
            purchase_price=data["purchase_price"],
            selling_price=data["selling_price"],
            quantity=data["quantity"],
            minimum_stock=data["minimum_stock"],
            created_date=data.get("created_date"),
        )


class PerishableProduct(Product):
    """Hierarchical inheritance: Product with an expiry date."""

    def __init__(self, product_id, name, category, purchase_price, selling_price, quantity, minimum_stock, expiry_date="", **kwargs):
        super().__init__(product_id, name, category, purchase_price, selling_price, quantity, minimum_stock, **kwargs)
        self.__expiry_date = ""
        self.expiry_date = expiry_date or "2027-01-31"

    @property
    def expiry_date(self):
        return self.__expiry_date

    @expiry_date.setter
    def expiry_date(self, value):
        cleaned = str(value).strip()
        if not cleaned:
            raise ValueError("Expiry date cannot be empty for perishable products.")
        self.__expiry_date = cleaned

    def calculate_value(self):
        # Apply a conservative 5% spoilage allowance when valuing perishable stock.
        return round(super().calculate_value() * 0.95, 2)

    def display_details(self):
        return f"{super().display_details()} | Expires: {self.expiry_date}"

    def to_dict(self):
        data = super().to_dict()
        data["expiry_date"] = self.expiry_date
        return data

    @classmethod
    def from_dict(cls, data):
        return cls(
            product_id=data["product_id"],
            name=data["name"],
            category=data["category"],
            purchase_price=data["purchase_price"],
            selling_price=data["selling_price"],
            quantity=data["quantity"],
            minimum_stock=data["minimum_stock"],
            expiry_date=data.get("expiry_date", "2027-01-31"),
            created_date=data.get("created_date"),
        )


class ElectronicProduct(Product):
    """Hierarchical inheritance: Product with a warranty period in months."""

    def __init__(self, product_id, name, category, purchase_price, selling_price, quantity, minimum_stock, warranty_months=12, **kwargs):
        super().__init__(product_id, name, category, purchase_price, selling_price, quantity, minimum_stock, **kwargs)
        self.__warranty_months = 12
        self.warranty_months = warranty_months

    @property
    def warranty_months(self):
        return self.__warranty_months

    @warranty_months.setter
    def warranty_months(self, value):
        months = int(value)
        if months < 0:
            raise ValueError("Warranty months cannot be negative.")
        self.__warranty_months = months

    def calculate_value(self):
        return round(self.purchase_price * self.quantity, 2)

    def display_details(self):
        return f"{super().display_details()} | Warranty: {self.warranty_months} months"

    def to_dict(self):
        data = super().to_dict()
        data["warranty_months"] = self.warranty_months
        return data

    @classmethod
    def from_dict(cls, data):
        return cls(
            product_id=data["product_id"],
            name=data["name"],
            category=data["category"],
            purchase_price=data["purchase_price"],
            selling_price=data["selling_price"],
            quantity=data["quantity"],
            minimum_stock=data["minimum_stock"],
            warranty_months=data.get("warranty_months", 12),
            created_date=data.get("created_date"),
        )


class DiscountableMixin:
    """Mixin adding promotional discount support for hybrid inheritance (Day 21)."""

    def __init__(self, discount_percent=0.0, **kwargs):
        super().__init__(**kwargs)
        self.__discount_percent = 0.0
        self.discount_percent = discount_percent

    @property
    def discount_percent(self):
        return self.__discount_percent

    @discount_percent.setter
    def discount_percent(self, value):
        pct = float(value)
        if pct < 0 or pct > 100:
            raise ValueError("Discount percent must be between 0 and 100.")
        self.__discount_percent = round(pct, 2)

    def discounted_price(self, price):
        return round(price * (1 - self.discount_percent / 100.0), 2)


class TrackedProduct(Product, DiscountableMixin):
    """Hybrid inheritance: BaseEntity -> Product + DiscountableMixin with SKU tracking."""

    def __init__(
        self,
        product_id,
        name,
        category,
        purchase_price,
        selling_price,
        quantity,
        minimum_stock,
        sku="",
        discount_percent=0.0,
        **kwargs,
    ):
        super().__init__(
            product_id=product_id,
            name=name,
            category=category,
            purchase_price=purchase_price,
            selling_price=selling_price,
            quantity=quantity,
            minimum_stock=minimum_stock,
            discount_percent=discount_percent,
            **kwargs,
        )
        self.__sku = ""
        self.sku = sku or f"SKU-{product_id}"

    @property
    def sku(self):
        return self.__sku

    @sku.setter
    def sku(self, value):
        cleaned = str(value).strip()
        if not cleaned:
            raise ValueError("SKU cannot be empty.")
        self.__sku = cleaned

    def calculate_value(self):
        return round(self.discounted_price(self.selling_price) * self.quantity, 2)

    def display_details(self):
        return f"{super().display_details()} | SKU: {self.sku} | Promo: {self.discount_percent:.1f}%"

    def to_dict(self):
        data = super().to_dict()
        data["sku"] = self.sku
        data["discount_percent"] = self.discount_percent
        data["promo_price"] = self.discounted_price(self.selling_price)
        return data

    @classmethod
    def from_dict(cls, data):
        return cls(
            product_id=data["product_id"],
            name=data["name"],
            category=data["category"],
            purchase_price=data["purchase_price"],
            selling_price=data["selling_price"],
            quantity=data["quantity"],
            minimum_stock=data["minimum_stock"],
            sku=data.get("sku", f"SKU-{data['product_id']}"),
            discount_percent=data.get("discount_percent", 0.0),
            created_date=data.get("created_date"),
        )


PRODUCT_TYPES = {
    "Product": Product,
    "PerishableProduct": PerishableProduct,
    "ElectronicProduct": ElectronicProduct,
    "TrackedProduct": TrackedProduct,
}
