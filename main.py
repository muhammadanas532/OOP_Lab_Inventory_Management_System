import os

from shared.console_utils import confirm_action, print_header
from shared.registry import AppRegistry
from shared.storage import JsonStore


def build_console_app(root_dir=None, store_path=None):
    if root_dir is None:
        root_dir = os.path.dirname(os.path.abspath(__file__))
    store = JsonStore(store_path)
    registry = AppRegistry(root_dir, store)
    registry.discover_modules()
    registry.run_seed_hooks(force=False)
    return registry


def show_all_mro(registry):
    print_header("SYSTEM-WIDE METHOD RESOLUTION ORDER (MRO)")
    for mod in registry.get_mro_report():
        print(f"\n[{mod['module']}]")
        for cls_info in mod["classes"]:
            print(f"  {cls_info['class_name']}: {' -> '.join(cls_info['mro'])}")


def run_console():
    registry = build_console_app()

    while True:
        print_header("SMART INVENTORY MANAGEMENT SYSTEM")
        if not registry.console_menus:
            print("No member modules are currently installed.")
        else:
            for idx, item in enumerate(registry.console_menus, start=1):
                print(f"{idx}. {item['label']}")
        mro_idx = len(registry.console_menus) + 1
        reset_idx = mro_idx + 1
        print(f"{mro_idx}. View MRO (All Loaded Modules)")
        print(f"{reset_idx}. Reset Demo Data")
        print("0. Exit")

        raw = input("\nEnter choice: ").strip()
        if raw == "0":
            print("Goodbye.")
            break
        if not raw.isdigit():
            print("Invalid choice. Please enter a number.")
            continue
        choice = int(raw)
        if 1 <= choice <= len(registry.console_menus):
            registry.console_menus[choice - 1]["runner"]()
        elif choice == mro_idx:
            show_all_mro(registry)
        elif choice == reset_idx:
            if confirm_action("Reset all data back to default demo records? (y/n): "):
                registry.run_seed_hooks(force=True)
                print("Demo data reset successfully.")
            else:
                print("Reset cancelled.")
        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    run_console()
