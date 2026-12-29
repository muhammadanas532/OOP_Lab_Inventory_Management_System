import importlib.util
import os
import re
import sys

from shared.http_utils import AppError


class AppRegistry:
    """Central discovery registry so modules communicate without importing each other."""

    def __init__(self, root_dir, store):
        self.root_dir = root_dir
        self.store = store
        self.modules = []
        self.services = {}
        self.routes = []
        self.pages = []
        self.console_menus = []
        self.seed_hooks = []
        self.delete_guards = {"product": [], "supplier": []}
        self.mro_classes = {}

    def register_module(self, key, title, owner):
        self.modules.append({"key": key, "title": title, "owner": owner})

    def register_service(self, name, service):
        self.services[name] = service

    def get_service(self, name):
        return self.services.get(name)

    def require_service(self, name, feature_label="This feature"):
        service = self.services.get(name)
        if service is None:
            friendly = name.replace("_", " ").title()
            raise AppError(
                f"{feature_label} requires the {friendly} module, which is not currently installed.",
                status_code=400,
            )
        return service

    def register_route(self, method, pattern, handler):
        compiled = re.compile(f"^{pattern}$")
        self.routes.append((method.upper(), compiled, handler))

    def register_page(self, page_id, title, url_path, group, order, html_file, js_file=None, is_home=False):
        self.pages.append({
            "id": page_id,
            "title": title,
            "path": url_path,
            "group": group,
            "order": order,
            "html_file": html_file,
            "js_file": js_file,
            "is_home": is_home,
        })
        self.pages.sort(key=lambda item: (item["order"], item["title"]))

    def register_console_menu(self, order, label, runner):
        self.console_menus.append({"order": order, "label": label, "runner": runner})
        self.console_menus.sort(key=lambda item: item["order"])

    def register_seed_hook(self, order, key, hook):
        self.seed_hooks.append({"order": order, "key": key, "hook": hook})
        self.seed_hooks.sort(key=lambda item: item["order"])

    def register_delete_guard(self, entity_type, guard_fn):
        self.delete_guards.setdefault(entity_type, []).append(guard_fn)

    def check_delete_allowed(self, entity_type, entity_id):
        for guard_fn in self.delete_guards.get(entity_type, []):
            blocked, reason = guard_fn(entity_id)
            if blocked:
                return False, reason
        return True, ""

    def register_mro_classes(self, module_key, classes):
        self.mro_classes[module_key] = classes

    def get_mro_report(self):
        report = []
        for module_key, classes in self.mro_classes.items():
            items = []
            for cls in classes:
                items.append({
                    "class_name": cls.__name__,
                    "bases": [base.__name__ for base in cls.__bases__],
                    "mro": [entry.__name__ for entry in cls.mro()],
                })
            report.append({"module": module_key, "classes": items})
        return report

    def run_seed_hooks(self, force=False):
        if force:
            self.store.reset_all()
            for service in self.services.values():
                if hasattr(service, "clear"):
                    service.clear()
        for entry in self.seed_hooks:
            key = entry["key"]
            if force or not self.store.is_seeded(key):
                entry["hook"](self)
                self.store.mark_seeded(key)

    def match_route(self, method, path):
        target_method = method.upper()
        for route_method, pattern, handler in self.routes:
            if route_method != target_method:
                continue
            match = pattern.match(path)
            if match:
                return handler, match.groupdict()
        return None, {}

    def get_home_path(self):
        for page in self.pages:
            if page.get("is_home"):
                return page["path"]
        if self.pages:
            return self.pages[0]["path"]
        return "/no-modules"

    def discover_modules(self):
        if not os.path.isdir(self.root_dir):
            return
        if self.root_dir not in sys.path:
            sys.path.insert(0, self.root_dir)
        entries = sorted(os.listdir(self.root_dir))
        for name in entries:
            if not name.startswith("Member_"):
                continue
            folder = os.path.join(self.root_dir, name)
            module_file = os.path.join(folder, "module.py")
            if not os.path.isdir(folder) or not os.path.isfile(module_file):
                continue
            if name not in sys.modules:
                pkg_spec = importlib.util.spec_from_file_location(
                    name,
                    os.path.join(folder, "__init__.py"),
                    submodule_search_locations=[folder],
                )
                if pkg_spec is not None:
                    pkg_mod = importlib.util.module_from_spec(pkg_spec)
                    pkg_mod.__path__ = [folder]
                    sys.modules[name] = pkg_mod
            mod_name = f"{name}.module"
            spec = importlib.util.spec_from_file_location(mod_name, module_file)
            if spec is None or spec.loader is None:
                continue
            module_obj = importlib.util.module_from_spec(spec)
            module_obj.__package__ = name
            sys.modules[mod_name] = module_obj
            spec.loader.exec_module(module_obj)
            if hasattr(module_obj, "register"):
                module_obj.register(self)
