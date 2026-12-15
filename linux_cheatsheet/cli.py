import argparse
import json
import sys
from importlib import resources
from pathlib import Path

CUSTOM_DIR = Path.home() / ".linux_cheatsheet"
CUSTOM_FILE = CUSTOM_DIR / "custom.json"


class CheatsheetDataError(Exception):
    pass


def validate_commands(data: object, source: str) -> dict:
    if not isinstance(data, dict):
        raise CheatsheetDataError(f"{source} must contain a JSON object of categories.")

    for category, items in data.items():
        if not isinstance(category, str) or not category.strip():
            raise CheatsheetDataError(f"{source} contains an invalid category name.")
        if not isinstance(items, list):
            raise CheatsheetDataError(f"{source}: category '{category}' must contain a list.")
        for index, item in enumerate(items, 1):
            location = f"{source}: category '{category}', entry {index}"
            if not isinstance(item, dict):
                raise CheatsheetDataError(f"{location} must be a JSON object.")
            for field in ("cmd", "desc"):
                if not isinstance(item.get(field), str):
                    raise CheatsheetDataError(f"{location} must have a string '{field}' field.")
            if "example" in item and not isinstance(item["example"], str):
                raise CheatsheetDataError(f"{location} must have a string 'example' field.")
            if "tags" in item and (
                not isinstance(item["tags"], list)
                or not all(isinstance(tag, str) for tag in item["tags"])
            ):
                raise CheatsheetDataError(f"{location} must have a list of string 'tags'.")
    return data


def read_commands(text: str, source: str) -> dict:
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise CheatsheetDataError(
            f"{source} contains invalid JSON at line {exc.lineno}, column {exc.colno}."
        ) from exc
    return validate_commands(data, source)


def load_builtin() -> dict:
    source = "built-in commands"
    try:
        data_text = resources.files("linux_cheatsheet").joinpath("commands.json").read_text(
            encoding="utf-8"
        )
    except (OSError, UnicodeError) as exc:
        raise CheatsheetDataError(f"Unable to read {source}: {exc}") from exc
    return read_commands(data_text, source)


def load_custom() -> dict:
    try:
        data_text = CUSTOM_FILE.read_text(encoding="utf-8")
    except FileNotFoundError:
        return {}
    except (OSError, UnicodeError) as exc:
        raise CheatsheetDataError(f"Unable to read custom commands from {CUSTOM_FILE}: {exc}") from exc
    return read_commands(data_text, str(CUSTOM_FILE))


def save_custom(data: dict) -> None:
    try:
        CUSTOM_DIR.mkdir(parents=True, exist_ok=True)
        CUSTOM_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise CheatsheetDataError(f"Unable to save custom commands to {CUSTOM_FILE}: {exc}") from exc


def load_all() -> dict:
    merged = {}
    for cat, items in load_builtin().items():
        merged[cat] = [{**item, "custom": False} for item in items]
    for cat, items in load_custom().items():
        merged.setdefault(cat, []).extend([{**item, "custom": True} for item in items])
    return merged


def print_entry(item: dict) -> None:
    badge = " [Custom]" if item.get("custom") else ""
    print(f"\n  $ {item['cmd']}{badge}")
    print(f"    {item['desc']}")
    if item.get("example"):
        print(f"    Example: {item['example']}")


def cmd_list(_args) -> None:
    data = load_all()
    print("\nAvailable Categories:")
    for idx, (cat, items) in enumerate(data.items(), 1):
        print(f"  {idx}. {cat} ({len(items)} commands)")


def cmd_cat(args) -> None:
    data = load_all()
    query = args.name.lower()
    matches = [cat for cat in data if query in cat.lower()]
    if not matches:
        print(f"No category matching '{args.name}'. Run 'lcs list' to see categories.")
        return
    for cat in matches:
        print(f"\n=== {cat} ===")
        for item in data[cat]:
            print_entry(item)


def cmd_search(args) -> None:
    data = load_all()
    kw = args.keyword.lower()
    found = 0
    for cat, items in data.items():
        for item in items:
            haystack = " ".join([
                cat,
                item["cmd"],
                item["desc"],
                " ".join(item.get("tags", []))
            ]).lower()
            if kw in haystack:
                if found == 0:
                    print(f"\nSearch results for '{args.keyword}':")
                print(f"\n[{cat}]", end="")
                print_entry(item)
                found += 1
    if found == 0:
        print(f"No commands found matching '{args.keyword}'.")


def cmd_add(_args) -> None:
    custom_data = load_custom()
    cat = input("Category (e.g., Networking & Ports or Custom): ").strip() or "Custom"
    cmd = input("Command syntax: ").strip()
    if not cmd:
        print("Aborted: command syntax cannot be empty.")
        return
    desc = input("Description: ").strip()
    example = input("Example (optional): ").strip()
    tags_raw = input("Tags (comma-separated, optional): ").strip()
    tags = [t.strip() for t in tags_raw.split(",") if t.strip()]

    custom_data.setdefault(cat, []).append({
        "cmd": cmd,
        "desc": desc,
        "example": example,
        "tags": tags
    })
    save_custom(custom_data)
    print(f"Saved '{cmd}' under [{cat}].")


def cmd_custom(args) -> None:
    custom_data = load_custom()
    flat = [(cat, idx, item) for cat, items in custom_data.items() for idx, item in enumerate(items)]
    if not flat:
        print("No custom commands saved yet. Use 'lcs add' to create one.")
        return

    if args.delete is not None:
        target = args.delete - 1
        if 0 <= target < len(flat):
            cat, idx, removed = flat[target]
            custom_data[cat].pop(idx)
            if not custom_data[cat]:
                del custom_data[cat]
            save_custom(custom_data)
            print(f"Deleted custom command: {removed['cmd']}")
        else:
            print("Invalid number.")
        return

    print("\nYour Saved Custom Commands:")
    for num, (cat, _, item) in enumerate(flat, 1):
        print(f"  {num}. [{cat}] {item['cmd']} — {item['desc']}")
    print("\nTip: Delete an entry with 'lcs custom --delete <number>'")


def main() -> None:
    parser = argparse.ArgumentParser(prog="lcs", description="Lightweight Linux Cheat Sheet CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", help="List all command categories")
    p_list.set_defaults(func=cmd_list)

    p_cat = sub.add_parser("cat", help="Show commands in a category")
    p_cat.add_argument("name", help="Category name or partial match")
    p_cat.set_defaults(func=cmd_cat)

    p_search = sub.add_parser("search", help="Search commands by keyword or tag")
    p_search.add_argument("keyword", help="Keyword to search")
    p_search.set_defaults(func=cmd_search)

    p_add = sub.add_parser("add", help="Save a custom command syntax")
    p_add.set_defaults(func=cmd_add)

    p_custom = sub.add_parser("custom", help="View or delete saved custom commands")
    p_custom.add_argument("--delete", type=int, help="Number of the custom command to delete")
    p_custom.set_defaults(func=cmd_custom)

    args = parser.parse_args()
    try:
        args.func(args)
    except CheatsheetDataError as exc:
        print(f"lcs: error: {exc}", file=sys.stderr)
        raise SystemExit(2) from exc


if __name__ == "__main__":
    main()