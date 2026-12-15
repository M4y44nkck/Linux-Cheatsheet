import sys

from linux_cheatsheet.cli import CheatsheetDataError, load_builtin


def load_commands() -> dict:
    return load_builtin()


def show_category(data, category):
    category = category.lower()
    matches = [name for name in data if category in name.lower()]
    if not matches:
        print(f"\nCategory '{category}' not found.")
        print(f"Available categories: {', '.join(data.keys())}\n")
        return

    for name in matches:
        print(f"\n{name.upper()} COMMANDS")
        print("-" * 55)
        for item in data[name]:
            print(f"  {item['cmd']:<26} -> {item['desc']}")
        print()


def main():
    try:
        data = load_commands()
        if len(sys.argv) < 2:
            print("\nUsage: python cheatsheet.py <category>")
            print(f"Available categories: {', '.join(data.keys())}\n")
            return
        show_category(data, sys.argv[1])
    except CheatsheetDataError as exc:
        print(f"cheatsheet: error: {exc}", file=sys.stderr)
        raise SystemExit(2) from exc

if __name__ == "__main__":
    main()