#!/usr/bin/env python3
"""Find files with identical content. Nothing is ever deleted.

  python find_duplicates.py FOLDER [FOLDER ...]
  python find_duplicates.py FOLDER --min-size 1MB --out duplicates.xlsx
  python find_duplicates.py FOLDER --prefer FOLDER/Photos --move-to COPIES       moves the copies into another folder; one file of each group stays
  python find_duplicates.py --undo COPIES/moved.csv                              puts everything back
"""
import argparse
import csv
import hashlib
import os
import re
import shutil
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from files import save, table

SKIP = {".git", "node_modules", "__pycache__", ".venv", "venv", "$RECYCLE.BIN", "System Volume Information", ".Trash", ".Trashes", "Library", "AppData", "Windows", "Program Files", "Program Files (x86)"}  # programs need their copies


def size(text):
    m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*([KMG]?)[BO]?", text.strip().upper().replace(",", "."))
    if not m:
        raise argparse.ArgumentTypeError(f"{text!r} is not a size such as 500KB or 1MB")
    return int(float(m[1]) * 1024 ** " KMG".index(m[2] or " "))


def human(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024


def digest(path, limit=None):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        if limit:
            h.update(f.read(limit))
        else:
            while block := f.read(1 << 20):
                h.update(block)
    return h.digest()


def move(groups, target, roots):
    """Moves every copy but the first of each group into target, under its old path, and writes the list that --undo reads."""
    done = freed = 0
    os.makedirs(target, exist_ok=True)
    log = os.path.join(target, "moved.csv")
    start = not os.path.exists(log)
    for _, each, files in groups:
        for path, _ in files[1:]:
            root = next(r for r in roots if os.path.abspath(path).startswith(r + os.sep))
            place = os.path.join(target, os.path.basename(root), os.path.relpath(os.path.abspath(path), root))
            stem, end = os.path.splitext(place)
            n = 1
            while os.path.exists(place):
                n += 1
                place = f"{stem} ({n}){end}"
            os.makedirs(os.path.dirname(place), exist_ok=True)
            try:
                shutil.move(path, place)
            except OSError as e:
                print(f"note: {path} stays where it is: {e.strerror or e}")
                continue
            with open(log, "a", encoding="utf-8-sig" if start else "utf-8", newline="") as f:  # after every file, so that nothing is lost when it stops halfway
                csv.writer(f).writerows([["was at", "is now at"]] * start + [[os.path.abspath(path), os.path.abspath(place)]])
            start, done, freed = False, done + 1, freed + each
    print(f"{done} copies ({human(freed)}) moved to {target}. Look at a few files, then delete that folder. To put them back: --undo {log}")


def undo(path):
    back = 0
    rows = table(path, need=("was at",))
    if not {"was at", "is now at"} <= set(rows.columns):
        sys.exit(f"error: {path} is not the file moved.csv that --move-to writes")
    for _, r in rows:
        if os.path.exists(r["is now at"]) and not os.path.exists(r["was at"]):
            os.makedirs(os.path.dirname(r["was at"]), exist_ok=True)
            shutil.move(r["is now at"], r["was at"])
            back += 1
        else:
            print(f"left alone: {r['is now at']}")
    print(f"{back} files are back at their old place")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("folders", nargs="*")
    p.add_argument("--min-size", type=size, default=1)
    p.add_argument("--prefer", action="append", default=[], metavar="FOLDER", help="keep the copy in this folder; may be repeated, the first one counts most")
    p.add_argument("--out", "--csv", help="also write the groups to this .xlsx or .csv file")
    p.add_argument("--move-to", metavar="FOLDER", help="move the copies there, after the user has seen the list")
    p.add_argument("--undo", metavar="MOVED_CSV")
    p.add_argument("--top", type=int, default=20, help="groups to print")
    a = p.parse_args()
    if a.undo:
        return undo(a.undo)
    if not a.folders:
        p.error("name a folder")
    roots, prefer = [os.path.abspath(f) for f in a.folders], [os.path.abspath(f) for f in a.prefer]
    if a.move_to and any((os.path.abspath(a.move_to) + os.sep).startswith(r + os.sep) for r in roots):
        sys.exit("error: choose a folder for the copies that does not lie inside the searched one")
    by_size, seen, unreadable = defaultdict(list), set(), 0
    for root in a.folders:
        if not os.path.isdir(root):
            sys.exit(f"error: {root} is not a folder")
        for folder, dirs, names in os.walk(root):
            dirs[:] = [d for d in dirs if d not in SKIP]
            for n in names:
                path = os.path.join(folder, n)
                try:
                    s = os.lstat(path)
                    if os.path.islink(path) or s.st_size < max(a.min_size, 1) or (s.st_ino and (s.st_dev, s.st_ino) in seen):
                        continue
                    seen.add((s.st_dev, s.st_ino))
                    by_size[s.st_size].append((path, s.st_mtime))
                except OSError:
                    unreadable += 1
    groups = []
    liked = lambda path: next((i for i, f in enumerate(prefer) if os.path.abspath(path).startswith(f + os.sep)), len(prefer))
    order = lambda f: (liked(f[0]), int(f[1]), len(f[0]), f[0])  # the file that stays: in a preferred folder, then the oldest, then the shortest path
    for bytes_, files in by_size.items():
        parts = [files]
        for limit in (65536, None):  # the first 64 KB rule out most files quickly
            if limit and bytes_ <= limit:
                continue
            split = defaultdict(list)
            for f in [f for g in parts for f in g]:
                try:
                    split[digest(f[0], limit)].append(f)
                except OSError:
                    unreadable += 1
            parts = [g for g in split.values() if len(g) > 1]
        groups += [(bytes_ * (len(g) - 1), bytes_, sorted(g, key=order)) for g in parts]
    groups.sort(key=lambda g: (-g[0], g[2][0][0]))
    print(f"{len(seen)} files checked. {len(groups)} groups of identical files waste {human(sum(g[0] for g in groups))}\n")
    for waste, each, files in groups[:a.top]:
        print(f"{len(files)} copies of {human(each)}, {human(waste)} too much")
        for i, (path, when) in enumerate(files):
            print(f"  {'keep' if not i else 'copy'}  {date.fromtimestamp(when)}  {path}")
    if len(groups) > a.top:
        print(f"... and {len(groups) - a.top} more groups (--top {len(groups)} or --out FILE shows all)")
    if unreadable:
        print(f"note: {unreadable} files could not be read")
    if a.out:
        save(a.out, [["group", "suggestion", "bytes", "modified", "path"], *([n, "copy" if i else "keep", each, date.fromtimestamp(t), path] for n, (_, each, files) in enumerate(groups, 1) for i, (path, t) in enumerate(files))], "Copies")
    if a.move_to and groups:
        print()
        move(groups, a.move_to, roots)


if __name__ == "__main__":
    main()
