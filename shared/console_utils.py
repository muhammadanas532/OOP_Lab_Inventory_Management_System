def format_rs(amount):
    return f"Rs. {float(amount):,.2f}"


def print_header(title, width=62, symbol="="):
    line = ""
    for _ in range(1):
        for _ in range(width):
            line += symbol
    print("\n" + line)
    print(title.center(width))
    print(line)


def build_stock_bar(quantity, minimum_stock, width=20):
    reference = max(minimum_stock * 3, quantity, 1)
    filled = int(round((quantity / reference) * width))
    filled = max(0, min(width, filled))
    bar = ""
    for idx in range(width):
        bar += "#" if idx < filled else "-"
    return f"[{bar}]"


def read_non_empty(prompt, allow_blank=False):
    while True:
        value = input(prompt).strip()
        if value or allow_blank:
            return value
        print("Input cannot be empty. Please try again.")


def read_int(prompt, min_value=None, allow_blank=False):
    while True:
        raw = input(prompt).strip()
        if allow_blank and raw == "":
            return None
        try:
            value = int(raw)
        except ValueError:
            print("Please enter a valid whole number.")
            continue
        if min_value is not None and value < min_value:
            print(f"Value must be at least {min_value}.")
            continue
        return value


def read_float(prompt, min_value=None, max_value=None, allow_blank=False):
    while True:
        raw = input(prompt).strip()
        if allow_blank and raw == "":
            return None
        try:
            value = float(raw)
        except ValueError:
            print("Please enter a valid number.")
            continue
        if min_value is not None and value < min_value:
            print(f"Value must be at least {min_value}.")
            continue
        if max_value is not None and value > max_value:
            print(f"Value must be at most {max_value}.")
            continue
        return value


def confirm_action(prompt="Are you sure? (y/n): "):
    while True:
        raw = input(prompt).strip().lower()
        if raw in ("y", "yes"):
            return True
        if raw in ("n", "no"):
            return False
        print("Please enter 'y' or 'n'.")


def print_mro(classes):
    print_header("METHOD RESOLUTION ORDER (MRO)")
    for cls in classes:
        chain = " -> ".join(item.__name__ for item in cls.mro())
        print(f"{cls.__name__}:")
        print(f"  {chain}")
