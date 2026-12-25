#!/usr/bin/env python3
"""Condense a log file into its repeating messages.

  python log_summary.py app.log --top 20
  python log_summary.py app.log --since "2026-12-26 14:00"
  python log_summary.py app.log --around "connection refused"
"""
import argparse
import gzip
import re
import sys
from collections import Counter, deque
from datetime import datetime

sys.stdout.reconfigure(encoding="utf-8")
TIMES = [
    (re.compile(r"\d{4}-\d\d-\d\d[T ]\d\d:\d\d:\d\d"), lambda s: datetime.fromisoformat(s.replace("T", " "))),
    (re.compile(r"\d\d/[A-Z][a-z]{2}/\d{4}:\d\d:\d\d:\d\d"), lambda s: datetime.strptime(s, "%d/%b/%Y:%H:%M:%S")),
    (re.compile(r"\d{4}/\d\d/\d\d \d\d:\d\d:\d\d"), lambda s: datetime.strptime(s, "%Y/%m/%d %H:%M:%S")),
    (re.compile(r"\b[A-Z][a-z]{2} [ \d]\d \d\d:\d\d:\d\d"), lambda s: datetime.strptime(f"{datetime.now().year} {s}", "%Y %b %d %H:%M:%S")),
]
MASKS = [(re.compile(rx), to) for rx, to in (
    (r"\x1b\[[0-9;]*m", ""),
    (r"\d{4}[-/]\d\d[-/]\d\d[T ]\d\d:\d\d:\d\d(?:[.,]\d+)?(?:Z|[+-]\d\d:?\d\d)?|\d\d/[A-Z][a-z]{2}/\d{4}:\d\d:\d\d:\d\d(?: [+-]\d{4})?|\b[A-Z][a-z]{2} [ \d]\d \d\d:\d\d:\d\d", ""),
    (r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b", "<id>"),
    (r"[\w.+-]+@[\w-]+\.[\w.-]+", "<email>"),
    (r"\b\d{1,3}(?:\.\d{1,3}){3}(?::\d+)?\b", "<ip>"),
    (r"\beyJ[\w-]+\.[\w-]+\.[\w-]*|\b(?=[0-9a-zA-Z_-]*\d)(?=[0-9a-zA-Z_-]*[a-zA-Z])[0-9a-zA-Z_-]{20,}\b", "<token>"),
    (r"\b0x[0-9a-fA-F]+\b|\b(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,}\b", "<hex>"),
    (r"(?<![\w<])[-+]?\d+(?:[.,:]\d+)*(?=(?:ms|s|m|h|kb|mb|gb|b|%|px)?\b|\W|$)", "<n>"),
    (r"\s+", " "),
)]
LEVELS = [("ERROR", re.compile(r"\b(?:FATAL|CRITICAL|EMERG|PANIC|ERROR|ERR|SEVERE)\b|\b(?:Exception|Traceback)\b|\w(?:Error|Exception)\b|\[error\]|\" 5\d\d ", re.I)),
          ("WARN", re.compile(r"\bWARN(?:ING)?\b|\" 4\d\d ", re.I))]


def lines(path):
    f = gzip.open(path, "rt", encoding="utf-8", errors="replace") if path.endswith(".gz") else open(path, encoding="utf-8", errors="replace")
    with f:
        for line in f:
            yield line.rstrip("\r\n")


def when(line):
    for rx, read in TIMES:
        if m := rx.search(line[:80]):
            try:
                return read(m[0])
            except ValueError:
                pass


def shape(line):
    for rx, to in MASKS:
        line = rx.sub(to, line)
    return line.strip(" -|[]:")[:300]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file")
    p.add_argument("--top", type=int, default=15, help="messages to show for each level")
    p.add_argument("--since", type=datetime.fromisoformat, help="mark what is new after this time")
    p.add_argument("--around", help="show the lines around the first match of this text")
    a = p.parse_args()
    if a.around:
        before, after, want = deque(maxlen=8), 0, shape(a.around).lower()
        for n, line in enumerate(lines(a.file), 1):
            if after:
                print(f"{n}: {line[:400]}")
                after -= 1
                if not after:
                    return
            elif a.around.lower() in line.lower() or want and want in shape(line).lower():
                print("\n".join(before))
                print(f"{n}: {line[:400]}   <----")
                after = 12
            else:
                before.append(f"{n}: {line[:400]}")
        if not after:
            sys.exit("not found")
        return
    count, first, last, level, late, total, now, per_hour = Counter(), {}, {}, {}, Counter(), 0, None, Counter()
    for line in lines(a.file):
        if not line.strip() or (line[0] in " \t" or line.startswith(("Caused by", "... "))) and total:
            continue
        total += 1
        now = when(line) or now
        k = shape(line)
        if k not in count:
            first[k] = now
            level[k] = next((name for name, rx in LEVELS if rx.search(line)), "other")
        count[k] += 1
        last[k] = now
        if a.since and now and now >= a.since:
            late[k] += 1
        if level[k] == "ERROR" and now:
            per_hour[now.replace(minute=0, second=0)] += 1
    if not total:
        sys.exit("error: the file is empty")
    print(f"{total:,} messages of {len(count):,} kinds" + (f", {min(t for t in first.values() if t)} to {max(t for t in last.values() if t)}" if any(first.values()) else ", without readable times"))
    if a.since:
        print(f"since {a.since}: {sum(late.values()):,} messages")
    if len(per_hour) > 1:
        worst, usual = per_hour.most_common(1)[0], sorted(per_hour.values())[len(per_hour) // 2]
        print(f"errors: {sum(per_hour.values()):,}, most in the hour from {worst[0]:%Y-%m-%d %H:%M} ({worst[1]:,}; a usual hour has {usual:,})")
    for name in ("ERROR", "WARN", "other"):
        kinds = [k for k in count if level[k] == name]
        fresh = lambda k: bool(a.since and first[k] and first[k] >= a.since)
        kinds.sort(key=lambda k: (not fresh(k), first[k] if fresh(k) else datetime.max, -count[k]))
        if kinds:
            print(f"\n{name}  ({sum(count[k] for k in kinds):,} messages)")
        for k in kinds[:a.top]:
            span = "" if not first[k] else f"  [{first[k]:%m-%d %H:%M}]" if first[k] == last[k] else f"  [{first[k]:%m-%d %H:%M} to {last[k]:%m-%d %H:%M}]"
            print(f"  {'NEW ' if fresh(k) else ''}{count[k]:,}x  {k[:220]}{span}")
        if len(kinds) > a.top:
            print(f"  ... and {len(kinds) - a.top} more kinds")


if __name__ == "__main__":
    try:
        main()
    except UnicodeDecodeError:
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
