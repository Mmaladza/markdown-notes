import os
import sys
import json
from pathlib import Path
from datetime import datetime

NOTES_DIR = Path.home() / ".markdown_notes"
NOTES_DIR.mkdir(exist_ok=True)
INDEX_FILE = NOTES_DIR / "index.json"


def load_index():
    if INDEX_FILE.exists():
        return json.loads(INDEX_FILE.read_text())
    return []


def save_index(idx):
    INDEX_FILE.write_text(json.dumps(idx, indent=2))


def new_note(title):
    idx = load_index()
    nid = (max(n["id"] for n in idx) + 1) if idx else 1
    fname = f"{nid:04d}_{title.lower().replace(' ', '_')}.md"
    path = NOTES_DIR / fname
    path.write_text(f"# {title}\n\n_Created: {datetime.now().strftime('%Y-%m-%d %H:%M')}_\n\n")
    idx.append({"id": nid, "title": title, "file": fname, "created": datetime.now().isoformat()})
    save_index(idx)
    print(f"Note #{nid} created: {path}")
    return path


def list_notes():
    idx = load_index()
    if not idx:
        print("No notes yet.")
        return
    for n in idx:
        print(f"  [{n['id']:3d}] {n['title']}")


def show_note(nid):
    idx = load_index()
    note = next((n for n in idx if n["id"] == nid), None)
    if not note:
        print(f"Note #{nid} not found")
        return
    path = NOTES_DIR / note["file"]
    print(path.read_text())


def main():
    args = sys.argv[1:]
    if not args or args[0] == "list":
        list_notes()
    elif args[0] == "new":
        title = " ".join(args[1:]) or "Untitled"
        new_note(title)
    elif args[0] == "show":
        show_note(int(args[1]))
    else:
        print("Commands: list, new <title>, show <id>")


if __name__ == "__main__":
    main()
