from datetime import datetime


def today_iso():
    return datetime.now().strftime("%Y-%m-%d %H:%M")


class BaseEntity:
    """Shared base entity (assigned to Member 1 on Day 18 of the project plan)."""

    def __init__(self, entity_id="", name="", created_date=None, **kwargs):
        super().__init__(**kwargs)
        self.__entity_id = ""
        self.__name = ""
        self.__created_date = created_date or today_iso()
        self.entity_id = entity_id
        self.name = name

    @property
    def entity_id(self):
        return self.__entity_id

    @entity_id.setter
    def entity_id(self, value):
        cleaned = str(value).strip()
        if not cleaned:
            raise ValueError("Entity ID cannot be empty.")
        self.__entity_id = cleaned

    @property
    def name(self):
        return self.__name

    @name.setter
    def name(self, value):
        cleaned = str(value).strip()
        if not cleaned:
            raise ValueError("Name cannot be empty.")
        self.__name = cleaned

    @property
    def created_date(self):
        return self.__created_date

    @created_date.setter
    def created_date(self, value):
        cleaned = str(value).strip()
        if not cleaned:
            raise ValueError("Created date cannot be empty.")
        self.__created_date = cleaned

    def display_details(self):
        return f"[{self.entity_id}] {self.name} (Created: {self.created_date})"

    def to_dict(self):
        return {
            "__type__": self.__class__.__name__,
            "entity_id": self.entity_id,
            "name": self.name,
            "created_date": self.created_date,
        }


class Transaction:
    """Shared base transaction (assigned to Member 3 on Day 18 of the project plan)."""

    def __init__(self, transaction_id="", created_date=None, status="Active", **kwargs):
        super().__init__(**kwargs)
        self.__transaction_id = ""
        self.__created_date = created_date or today_iso()
        self.__status = "Active"
        self.transaction_id = transaction_id
        self.status = status

    @property
    def transaction_id(self):
        return self.__transaction_id

    @transaction_id.setter
    def transaction_id(self, value):
        cleaned = str(value).strip()
        if not cleaned:
            raise ValueError("Transaction ID cannot be empty.")
        self.__transaction_id = cleaned

    @property
    def created_date(self):
        return self.__created_date

    @created_date.setter
    def created_date(self, value):
        cleaned = str(value).strip()
        if not cleaned:
            raise ValueError("Created date cannot be empty.")
        self.__created_date = cleaned

    @property
    def status(self):
        return self.__status

    @status.setter
    def status(self, value):
        cleaned = str(value).strip()
        if not cleaned:
            raise ValueError("Status cannot be empty.")
        self.__status = cleaned

    def display_details(self):
        return f"Transaction {self.transaction_id} | Status: {self.status} | Date: {self.created_date}"

    def to_dict(self):
        return {
            "__type__": self.__class__.__name__,
            "transaction_id": self.transaction_id,
            "created_date": self.created_date,
            "status": self.status,
        }


class PrintableMixin:
    """Shared formatting mixin (assigned to Member 1 on Day 20 of the project plan)."""

    def format_box(self, title, lines, width=56, border_char="="):
        # Nested loops build the ASCII border pattern required by Days 4 and 10.
        output = []
        top = ""
        for _ in range(1):
            for _ in range(width):
                top += border_char
        output.append(top)
        output.append(title.center(width))
        divider = ""
        for _ in range(1):
            for _ in range(width):
                divider += "-"
        output.append(divider)
        for line in lines:
            output.append(str(line))
        output.append(top)
        return "\n".join(output)

    @classmethod
    def get_mro_names(cls):
        return [item.__name__ for item in cls.mro()]


class SearchableMixin:
    """Shared search/filter/sort mixin (assigned to Member 1 on Day 20 of the project plan)."""

    def search_by_attr(self, items, attr_name, query):
        needle = str(query).strip().lower()
        return list(
            filter(
                lambda obj: needle in str(getattr(obj, attr_name, "")).lower(),
                items,
            )
        )

    def filter_items(self, items, predicate):
        return list(filter(predicate, items))

    def sort_items(self, items, key_func, reverse=False):
        return sorted(items, key=key_func, reverse=reverse)


def summary_report(entities):
    """Polymorphic report printer (assigned to Member 1 on Day 24 of the project plan)."""
    lines = []
    for entity in entities:
        lines.append(entity.display_details())
    return lines
