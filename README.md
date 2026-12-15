<div align="center">

# Linux Cheat Sheet CLI (`lcs`)

**Fast terminal reference for Linux commands + persistent custom syntax storage.**

[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![CLI](https://img.shields.io/badge/Interface-CLI-181717?style=for-the-badge&logo=gnu-bash&logoColor=white)](#usage)
[![Version](https://img.shields.io/badge/Release-v2.0.1-2ea44f?style=for-the-badge)](#)
[![License](https://img.shields.io/badge/License-MIT-blue?style=for-the-badge)](#license)

</div>

---

## Why `lcs`?

Looking up flags, permissions, network checks, or archive commands mid-task breaks flow. **`lcs`** keeps built-in categories right in your terminal while letting you save your own recurring commands to `~/.linux_cheatsheet/custom.json`.

* **Zero external dependencies:** Uses Python standard library (`argparse`, `json`, `pathlib`, `importlib.resources`).
* **Built-in + Custom merge:** Browse 10 core Linux categories alongside your personal syntax entries.
* **Fast lookup:** List categories, filter by category name, or search across commands, descriptions, and tags.
* **Manage custom commands:** Add new entries interactively (`lcs add`), view them (`lcs custom`), or remove old ones (`lcs custom --delete <n>`).

---

## Architecture

```text
lcs <command>
  ├── commands.json (packaged built-in categories) ──┐
  └── ~/.linux_cheatsheet/custom.json (user items) ─┴─▶ Merged CLI Output
```

---

## Installation

### 1. Editable Install (Local Development)

```bash
git clone https://github.com/M4y44nkck/Linux-Cheatsheet.git
cd Linux-Cheatsheet
pip install -e .
```

### 2. Build Distribution Wheels

```bash
pip install build
python -m build
```

---

## Usage

```bash
# List all available categories
lcs list

# Show commands inside a matching category
lcs cat "Networking & Ports"

# Search across commands, descriptions, and tags
lcs search ports

# Add a custom command interactively
lcs add

# View or delete saved custom commands
lcs custom
lcs custom --delete 1
```

Invalid or unreadable built-in/custom command data is reported as an error instead of causing a traceback.

---

## Included Categories

| Category | Focus |
| :--- | :--- |
| **File & Directory Management** | Listing, finding, copying, removing, symlinks |
| **Text Processing & Search** | `grep`, `tail`, `head`, `sed`, `awk`, `wc` |
| **Permissions & Ownership** | `chmod`, `chown` |
| **Process & Service Control** | `ps`, `kill`, `pkill`, `nohup`, `systemctl` |
| **System & Hardware Info** | `uname`, `free`, `lscpu`, `uptime`, `dmesg` |
| **Disk & Storage** | `df`, `du`, `lsblk` |
| **Networking & Ports** | `ip`, `ss`, `curl`, `dig`, `ufw` |
| **SSH & Remote Transfer** | `ssh`, `ssh-keygen`, `scp`, `rsync` |
| **Archives & Compression** | `tar`, `zip`, `unzip` |
| **User & Package Management** | `whoami`, `id`, `usermod`, `apt` |

---

## License

Released under the **MIT License**.