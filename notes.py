import os
import sys
import json
import re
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


def new_note(title, tags=None):
    idx = load_index()
    nid = (max(n["id"] for n in idx) + 1) if idx else 1
    fname = f"{nid:04d}_{re.sub(r'[^a-z0-9]+', '_', title.lower())}.md"
    path = NOTES_DIR / fname
    tag_line = f"Tags: {', '.join(tags)}\n\n" if tags else ""
    path.write_text(f"# {title}\n\n{tag_line}_Created: {datetime.now().strftime('%Y-%m-%d %H:%M')}_\n\n")
    idx.append({"id": nid, "title": title, "file": fname,
                "tags": tags or [], "created": datetime.now().isoformat()})
    save_index(idx)
    print(f"Note #{nid} created.")


def list_notes(tag_filter=None):
    idx = load_index()
    items = idx
    if tag_filter:
        items = [n for n in idx if tag_filter in n.get("tags", [])]
    if not items:
        print("No notes."); return
    for n in items:
        tag_str = f"  [{', '.join(n.get('tags', []))}]" if n.get("tags") else ""
        print(f"  [{n['id']:3d}] {n['title']:40s}{tag_str}")


def show_note(nid):
    idx = load_index()
    note = next((n for n in idx if n["id"] == nid), None)
    if not note:
        print(f"Note #{nid} not found"); return
    print((NOTES_DIR / note["file"]).read_text())


def search_notes(query):
    idx = load_index()
    q = query.lower()
    for n in idx:
        path = NOTES_DIR / n["file"]
        content = path.read_text().lower() if path.exists() else ""
        if q in n["title"].lower() or q in content or q in " ".join(n.get("tags", [])):
            print(f"  [{n['id']:3d}] {n['title']}")


def delete_note(nid):
    idx = load_index()
    note = next((n for n in idx if n["id"] == nid), None)
    if not note:
        print(f"Note #{nid} not found"); return
    (NOTES_DIR / note["file"]).unlink(missing_ok=True)
    save_index([n for n in idx if n["id"] != nid])
    print(f"Note #{nid} deleted.")


def main():
    args = sys.argv[1:]
    if not args or args[0] == "list":
        tag = args[1] if len(args) > 1 else None
        list_notes(tag)
    elif args[0] == "new":
        parts = " ".join(args[1:]).split(" --tags ")
        title = parts[0]
        tags = parts[1].split(",") if len(parts) > 1 else []
        new_note(title, [t.strip() for t in tags])
    elif args[0] == "show":
        show_note(int(args[1]))
    elif args[0] == "search":
        search_notes(" ".join(args[1:]))
    elif args[0] == "delete":
        delete_note(int(args[1]))
    else:
        print("Commands: list [tag], new <title> [--tags tag1,tag2], show <id>, search <q>, delete <id>")


if __name__ == "__main__":
    main()
