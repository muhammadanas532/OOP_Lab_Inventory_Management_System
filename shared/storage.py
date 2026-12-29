import json
import os
import tempfile


class JsonStore:
    """Atomic JSON persistence store backed by data/store.json."""

    def __init__(self, path=None):
        if path is None:
            root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            path = os.path.join(root, "data", "store.json")
        self.path = path
        self.data = {"meta": {"counters": {}, "seeded": {}}, "modules": {}}
        self.class_registry = {}
        self.load()

    def register_class(self, cls):
        self.class_registry[cls.__name__] = cls

    def instantiate(self, record):
        if not isinstance(record, dict):
            return record
        type_name = record.get("__type__")
        cls = self.class_registry.get(type_name)
        if cls is None:
            raise ValueError(f"Unknown record type: {type_name}")
        return cls.from_dict(record)

    def load(self):
        if not os.path.exists(self.path):
            self.data = {"meta": {"counters": {}, "seeded": {}}, "modules": {}}
            return
        with open(self.path, "r", encoding="utf-8") as handle:
            loaded = json.load(handle)
        if not isinstance(loaded, dict):
            loaded = {}
        loaded.setdefault("meta", {})
        loaded["meta"].setdefault("counters", {})
        loaded["meta"].setdefault("seeded", {})
        loaded.setdefault("modules", {})
        self.data = loaded

    def save(self):
        # Write to a temp file in the same folder first, then atomically replace.
        folder = os.path.dirname(self.path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        fd, temp_path = tempfile.mkstemp(prefix=".store_", suffix=".tmp", dir=folder)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                json.dump(self.data, handle, indent=2)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temp_path, self.path)
        except Exception:
            if os.path.exists(temp_path):
                os.remove(temp_path)
            raise

    def get_module_data(self, module_key, default=None):
        if module_key not in self.data["modules"]:
            self.data["modules"][module_key] = {} if default is None else default
        return self.data["modules"][module_key]

    def set_module_data(self, module_key, value):
        self.data["modules"][module_key] = value
        self.save()

    def is_seeded(self, module_key):
        return bool(self.data["meta"]["seeded"].get(module_key, False))

    def mark_seeded(self, module_key):
        self.data["meta"]["seeded"][module_key] = True
        self.save()

    def next_id(self, prefix, start=101, width=3):
        counters = self.data["meta"]["counters"]
        current = int(counters.get(prefix, start - 1)) + 1
        counters[prefix] = current
        return f"{prefix}{current:0{width}d}"

    def sync_counter(self, prefix, current_ids):
        counters = self.data["meta"]["counters"]
        best = int(counters.get(prefix, 0))
        for item_id in current_ids:
            if isinstance(item_id, str) and item_id.startswith(prefix):
                suffix = item_id[len(prefix):]
                if suffix.isdigit():
                    num = int(suffix)
                    if num > best:
                        best = num
        if best > 0:
            counters[prefix] = best

    def reset_all(self):
        self.data = {"meta": {"counters": {}, "seeded": {}}, "modules": {}}
        self.save()
