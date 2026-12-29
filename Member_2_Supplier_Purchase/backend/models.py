from shared.base import BaseEntity, Transaction

SUPPLIER_CATEGORIES = ["Electronics", "Furniture", "Stationery", "Groceries", "Accessories"]
VALID_ORDER_STATUSES = ("Pending", "Received", "Cancelled")


class Supplier(BaseEntity):
    """Base supplier entity inheriting from BaseEntity (single inheritance)."""

    def __init__(
        self,
        supplier_id,
        name,
        phone,
        email,
        address,
        specialty="Electronics",
        created_date=None,
        **kwargs,
    ):
        super().__init__(entity_id=supplier_id, name=name, created_date=created_date, **kwargs)
        self.__phone = ""
        self.__email = ""
        self.__address = ""
        self.__specialty = "Electronics"

        self.phone = phone
        self.email = email
        self.address = address
        self.specialty = specialty

    @property
    def supplier_id(self):
        return self.entity_id

    @supplier_id.setter
    def supplier_id(self, value):
        self.entity_id = value

    @property
    def phone(self):
        return self.__phone

    @phone.setter
    def phone(self, value):
        cleaned = str(value).strip()
        if not cleaned:
            raise ValueError("Phone number cannot be empty.")
        self.__phone = cleaned

    @property
    def email(self):
        return self.__email

    @email.setter
    def email(self, value):
        cleaned = str(value).strip()
        if not cleaned or "@" not in cleaned:
            raise ValueError("Enter a valid email address containing '@'.")
        self.__email = cleaned

    @property
    def address(self):
        return self.__address

    @address.setter
    def address(self, value):
        cleaned = str(value).strip()
        if not cleaned:
            raise ValueError("Address cannot be empty.")
        self.__address = cleaned

    @property
    def specialty(self):
        return self.__specialty

    @specialty.setter
    def specialty(self, value):
        cleaned = str(value).strip()
        if cleaned not in SUPPLIER_CATEGORIES:
            raise ValueError(f"Invalid specialty '{cleaned}'. Choose from: {', '.join(SUPPLIER_CATEGORIES)}.")
        self.__specialty = cleaned

    def calculate_shipping_fee(self, order_subtotal):
        return round(max(0.0, float(order_subtotal)) * 0.02, 2)

    def display_supplier(self):
        return self.display_details()

    def display_details(self):
        return (
            f"[{self.supplier_id}] {self.name} ({self.specialty}) | "
            f"{self.phone} | {self.email} | {self.address}"
        )

    def to_dict(self):
        data = super().to_dict()
        data.update({
            "supplier_id": self.supplier_id,
            "phone": self.phone,
            "email": self.email,
            "address": self.address,
            "specialty": self.specialty,
            "details": self.display_details(),
        })
        return data

    @classmethod
    def from_dict(cls, data):
        return cls(
            supplier_id=data["supplier_id"],
            name=data["name"],
            phone=data["phone"],
            email=data["email"],
            address=data["address"],
            specialty=data.get("specialty", "Electronics"),
            created_date=data.get("created_date"),
        )


class LocalSupplier(Supplier):
    """Hierarchical inheritance: domestic supplier with flat local delivery fee."""

    def __init__(self, supplier_id, name, phone, email, address, specialty="Electronics", city="Lahore", **kwargs):
        super().__init__(supplier_id, name, phone, email, address, specialty=specialty, **kwargs)
        self.__city = ""
        self.city = city or "Lahore"

    @property
    def city(self):
        return self.__city

    @city.setter
    def city(self, value):
        cleaned = str(value).strip()
        if not cleaned:
            raise ValueError("City cannot be empty.")
        self.__city = cleaned

    def calculate_shipping_fee(self, order_subtotal):
        subtotal = max(0.0, float(order_subtotal))
        # Free local delivery on bulk orders >= Rs. 25,000.
        if subtotal >= 25000:
            return 0.0
        return 500.0

    def display_details(self):
        return f"{super().display_details()} | Local City: {self.city}"

    def to_dict(self):
        data = super().to_dict()
        data["city"] = self.city
        return data

    @classmethod
    def from_dict(cls, data):
        return cls(
            supplier_id=data["supplier_id"],
            name=data["name"],
            phone=data["phone"],
            email=data["email"],
            address=data["address"],
            specialty=data.get("specialty", "Electronics"),
            city=data.get("city", "Lahore"),
            created_date=data.get("created_date"),
        )


class InternationalSupplier(Supplier):
    """Hierarchical inheritance: overseas supplier with customs and freight fee."""

    def __init__(
        self,
        supplier_id,
        name,
        phone,
        email,
        address,
        specialty="Electronics",
        country="China",
        customs_rate=8.0,
        **kwargs,
    ):
        super().__init__(supplier_id, name, phone, email, address, specialty=specialty, **kwargs)
        self.__country = ""
        self.__customs_rate = 0.0
        self.country = country or "China"
        self.customs_rate = customs_rate

    @property
    def country(self):
        return self.__country

    @country.setter
    def country(self, value):
        cleaned = str(value).strip()
        if not cleaned:
            raise ValueError("Country cannot be empty.")
        self.__country = cleaned

    @property
    def customs_rate(self):
        return self.__customs_rate

    @customs_rate.setter
    def customs_rate(self, value):
        rate = float(value)
        if rate < 0 or rate > 100:
            raise ValueError("Customs rate must be between 0 and 100%.")
        self.__customs_rate = round(rate, 2)

    def calculate_shipping_fee(self, order_subtotal):
        subtotal = max(0.0, float(order_subtotal))
        return round(2500.0 + subtotal * (self.customs_rate / 100.0), 2)

    def display_details(self):
        return f"{super().display_details()} | Country: {self.country} (Customs: {self.customs_rate:.1f}%)"

    def to_dict(self):
        data = super().to_dict()
        data["country"] = self.country
        data["customs_rate"] = self.customs_rate
        return data

    @classmethod
    def from_dict(cls, data):
        return cls(
            supplier_id=data["supplier_id"],
            name=data["name"],
            phone=data["phone"],
            email=data["email"],
            address=data["address"],
            specialty=data.get("specialty", "Electronics"),
            country=data.get("country", "China"),
            customs_rate=data.get("customs_rate", 8.0),
            created_date=data.get("created_date"),
        )


class AuditMixin:
    """Mixin adding compliance verification details for hybrid inheritance."""

    def __init__(self, verified_by="Compliance Team", audit_note="Verified", **kwargs):
        super().__init__(**kwargs)
        self.__verified_by = ""
        self.__audit_note = ""
        self.verified_by = verified_by or "Compliance Team"
        self.audit_note = audit_note or "Verified"

    @property
    def verified_by(self):
        return self.__verified_by

    @verified_by.setter
    def verified_by(self, value):
        cleaned = str(value).strip()
        if not cleaned:
            raise ValueError("Verified-by field cannot be empty.")
        self.__verified_by = cleaned

    @property
    def audit_note(self):
        return self.__audit_note

    @audit_note.setter
    def audit_note(self, value):
        self.__audit_note = str(value).strip() or "Verified"

    def audit_summary(self):
        return f"Verified by {self.verified_by} ({self.audit_note})"


class VerifiedInternationalSupplier(InternationalSupplier, AuditMixin):
    """Hybrid inheritance combining BaseEntity -> Supplier -> InternationalSupplier + AuditMixin."""

    def __init__(
        self,
        supplier_id,
        name,
        phone,
        email,
        address,
        specialty="Electronics",
        country="Germany",
        customs_rate=6.0,
        verified_by="Compliance Team",
        audit_note="ISO Checked",
        **kwargs,
    ):
        super().__init__(
            supplier_id=supplier_id,
            name=name,
            phone=phone,
            email=email,
            address=address,
            specialty=specialty,
            country=country,
            customs_rate=customs_rate,
            verified_by=verified_by,
            audit_note=audit_note,
            **kwargs,
        )

    def calculate_shipping_fee(self, order_subtotal):
        # Verified partners receive a 15% shipping discount.
        return round(super().calculate_shipping_fee(order_subtotal) * 0.85, 2)

    def display_details(self):
        return f"{super().display_details()} | {self.audit_summary()}"

    def to_dict(self):
        data = super().to_dict()
        data["verified_by"] = self.verified_by
        data["audit_note"] = self.audit_note
        return data

    @classmethod
    def from_dict(cls, data):
        return cls(
            supplier_id=data["supplier_id"],
            name=data["name"],
            phone=data["phone"],
            email=data["email"],
            address=data["address"],
            specialty=data.get("specialty", "Electronics"),
            country=data.get("country", "Germany"),
            customs_rate=data.get("customs_rate", 6.0),
            verified_by=data.get("verified_by", "Compliance Team"),
            audit_note=data.get("audit_note", "ISO Checked"),
            created_date=data.get("created_date"),
        )


class TaxableMixin:
    """Mixin calculating purchase tax for multiple inheritance in PurchaseOrder."""

    def __init__(self, tax_rate=5.0, **kwargs):
        super().__init__(**kwargs)
        self.__tax_rate = 0.0
        self.tax_rate = tax_rate

    @property
    def tax_rate(self):
        return self.__tax_rate

    @tax_rate.setter
    def tax_rate(self, value):
        rate = float(value)
        if rate < 0 or rate > 100:
            raise ValueError("Tax rate must be between 0 and 100%.")
        self.__tax_rate = round(rate, 2)

    def calculate_tax(self, subtotal):
        return round(max(0.0, float(subtotal)) * (self.tax_rate / 100.0), 2)


class PurchaseOrder(Transaction, TaxableMixin):
    """Multiple inheritance: Transaction + TaxableMixin with guarded status transitions."""

    def __init__(
        self,
        order_id,
        supplier_id,
        product_id,
        quantity,
        unit_cost,
        shipping_fee=0.0,
        tax_rate=5.0,
        status="Pending",
        product_name="",
        created_date=None,
        **kwargs,
    ):
        super().__init__(
            transaction_id=order_id,
            created_date=created_date,
            status=status,
            tax_rate=tax_rate,
            **kwargs,
        )
        self.__supplier_id = ""
        self.__product_id = ""
        self.__quantity = 1
        self.__unit_cost = 0.0
        self.__shipping_fee = 0.0
        self.__product_name = product_name or product_id

        self.supplier_id = supplier_id
        self.product_id = product_id
        self.quantity = quantity
        self.unit_cost = unit_cost
        self.shipping_fee = shipping_fee
        if status not in VALID_ORDER_STATUSES:
            raise ValueError(f"Invalid order status: {status}")

    @property
    def order_id(self):
        return self.transaction_id

    @property
    def supplier_id(self):
        return self.__supplier_id

    @supplier_id.setter
    def supplier_id(self, value):
        cleaned = str(value).strip()
        if not cleaned:
            raise ValueError("Supplier ID cannot be empty.")
        self.__supplier_id = cleaned

    @property
    def product_id(self):
        return self.__product_id

    @product_id.setter
    def product_id(self, value):
        cleaned = str(value).strip()
        if not cleaned:
            raise ValueError("Product ID cannot be empty.")
        self.__product_id = cleaned

    @property
    def product_name(self):
        return self.__product_name

    @property
    def quantity(self):
        return self.__quantity

    @quantity.setter
    def quantity(self, value):
        qty = int(value)
        if qty <= 0:
            raise ValueError("Order quantity must be greater than zero.")
        self.__quantity = qty

    @property
    def unit_cost(self):
        return self.__unit_cost

    @unit_cost.setter
    def unit_cost(self, value):
        cost = float(value)
        if cost < 0:
            raise ValueError("Unit cost cannot be negative.")
        self.__unit_cost = round(cost, 2)

    @property
    def shipping_fee(self):
        return self.__shipping_fee

    @shipping_fee.setter
    def shipping_fee(self, value):
        fee = float(value)
        if fee < 0:
            raise ValueError("Shipping fee cannot be negative.")
        self.__shipping_fee = round(fee, 2)

    def calculate_subtotal(self):
        return round(self.quantity * self.unit_cost, 2)

    def calculate_order_tax(self):
        return self.calculate_tax(self.calculate_subtotal())

    def calculate_order_total(self):
        subtotal = self.calculate_subtotal()
        tax = self.calculate_tax(subtotal)
        return round(subtotal + tax + self.shipping_fee, 2)

    def mark_received(self):
        if self.status != "Pending":
            raise ValueError(f"Order {self.order_id} is already {self.status} and cannot be received.")
        self.status = "Received"

    def mark_cancelled(self):
        if self.status != "Pending":
            raise ValueError(f"Order {self.order_id} is already {self.status} and cannot be cancelled.")
        self.status = "Cancelled"

    def display_purchase_order(self):
        return self.display_details()

    def display_details(self):
        return (
            f"PO {self.order_id} | Supplier: {self.supplier_id} | Product: {self.product_id} "
            f"x{self.quantity} @ Rs. {self.unit_cost:.2f} | Total: Rs. {self.calculate_order_total():.2f} | {self.status}"
        )

    def to_dict(self):
        data = super().to_dict()
        data.update({
            "order_id": self.order_id,
            "supplier_id": self.supplier_id,
            "product_id": self.product_id,
            "product_name": self.product_name,
            "quantity": self.quantity,
            "unit_cost": self.unit_cost,
            "tax_rate": self.tax_rate,
            "shipping_fee": self.shipping_fee,
            "subtotal": self.calculate_subtotal(),
            "tax_amount": self.calculate_order_tax(),
            "total_cost": self.calculate_order_total(),
            "details": self.display_details(),
        })
        return data

    @classmethod
    def from_dict(cls, data):
        return cls(
            order_id=data["order_id"],
            supplier_id=data["supplier_id"],
            product_id=data["product_id"],
            quantity=data["quantity"],
            unit_cost=data["unit_cost"],
            shipping_fee=data.get("shipping_fee", 0.0),
            tax_rate=data.get("tax_rate", 5.0),
            status=data.get("status", "Pending"),
            product_name=data.get("product_name", data["product_id"]),
            created_date=data.get("created_date"),
        )


SUPPLIER_TYPES = {
    "Supplier": Supplier,
    "LocalSupplier": LocalSupplier,
    "InternationalSupplier": InternationalSupplier,
    "VerifiedInternationalSupplier": VerifiedInternationalSupplier,
}
