#!/usr/bin/env python3
"""Find files with identical content. Nothing is changed or deleted.

  python find_duplicates.py FOLDER [FOLDER ...]
  python find_duplicates.py FOLDER --min-size 1MB --csv duplicates.csv
"""
import argparse
import csv
import hashlib
import os
import re
import sys
from collections import defaultdict
from datetime import date

sys.stdout.reconfigure(encoding="utf-8")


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


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("folders", nargs="+")
    p.add_argument("--min-size", type=size, default=1)
    p.add_argument("--csv", help="also write the groups to this file")
    p.add_argument("--top", type=int, default=20, help="groups to print")
    a = p.parse_args()
    by_size, seen, unreadable = defaultdict(list), set(), 0
    for root in a.folders:
        if not os.path.isdir(root):
            sys.exit(f"error: {root} is not a folder")
        for folder, dirs, names in os.walk(root):
            dirs[:] = [d for d in dirs if d != ".git"]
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
        groups += [(bytes_ * (len(g) - 1), bytes_, sorted(g, key=lambda f: (int(f[1]), len(f[0]), f[0]))) for g in parts]
    groups.sort(key=lambda g: (-g[0], g[2][0][0]))
    print(f"{len(seen)} files checked. {len(groups)} groups of identical files waste {human(sum(g[0] for g in groups))}\n")
    for waste, each, files in groups[:a.top]:
        print(f"{len(files)} copies of {human(each)}, {human(waste)} too much")
        for i, (path, when) in enumerate(files):
            print(f"  {'keep' if not i else 'copy'}  {date.fromtimestamp(when)}  {path}")
    if len(groups) > a.top:
        print(f"... and {len(groups) - a.top} more groups (--top {len(groups)} or --csv FILE shows all)")
    if unreadable:
        print(f"note: {unreadable} files could not be read")
    if a.csv:
        with open(a.csv, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["group", "suggestion", "bytes", "modified", "path"])
            for n, (_, each, files) in enumerate(groups, 1):
                w.writerows([n, "copy" if i else "keep", each, date.fromtimestamp(t), path] for i, (path, t) in enumerate(files))


if __name__ == "__main__":
    try:
        main()
    except (UnicodeDecodeError, csv.Error):
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
