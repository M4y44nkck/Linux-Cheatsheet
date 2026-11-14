import json
import os
import sys

def load_commands():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(base_dir, "commands.json")
    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)

def show_category(data, category):
    category = category.lower()
    if category not in data:
        print(f"\nCategory '{category}' not found.")
        print(f"Available categories: {', '.join(data.keys())}\n")
        return

    print(f"\n{category.upper()} COMMANDS")
    print("-" * 55)
    for item in data[category]:
        print(f"  {item['cmd']:<26} -> {item['desc']}")
    print()

def main():
    data = load_commands()

    if len(sys.argv) < 2:
        print("\nUsage: python cheatsheet.py <category>")
        print(f"Available categories: {', '.join(data.keys())}\n")
        return

    show_category(data, sys.argv[1])

if __name__ == "__main__":
    main()