#!/usr/bin/env python3
"""Show or remove the hidden data in photos. The pixels are never touched.

  python clean_photo.py photo.jpg --check
  python clean_photo.py photos/ -o clean/
"""
import argparse
import struct
import sys
import zlib
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
TAGS = {0x010F: "camera or phone maker", 0x0110: "camera or phone model", 0x0132: "date and time", 0x9003: "date and time",
        0x013B: "photographer's name", 0x8298: "copyright note", 0xA431: "camera serial number", 0x9286: "comment",
        0xA430: "camera owner's name", 0x0131: "software", 0x927C: "maker's private data"}


def read_exif(tiff):
    """What a block of EXIF data tells, and the rotation flag."""
    found, turn = [], 1
    try:
        e = {b"II": "<", b"MM": ">"}[tiff[:2]]
        todo, seen = [(struct.unpack(e + "I", tiff[4:8])[0], False)], set()
        while todo:
            at, gps = todo.pop()
            if at in seen or not at:
                continue
            seen.add(at)
            for i in range(struct.unpack(e + "H", tiff[at:at + 2])[0]):
                tag, kind, count = struct.unpack(e + "HHI", tiff[at + 2 + 12 * i:at + 10 + 12 * i])
                raw = tiff[at + 10 + 12 * i:at + 14 + 12 * i]
                if gps and tag in (2, 4):
                    found.append("GPS location")
                elif gps:
                    continue
                elif tag in (0x8769, 0x8825):
                    todo.append((struct.unpack(e + "I", raw)[0], tag == 0x8825))
                elif tag == 0x0112:
                    turn = struct.unpack(e + "H", raw[:2])[0]
                elif tag in TAGS:
                    found.append(TAGS[tag])
    except (KeyError, struct.error, IndexError):
        found.append("EXIF data that could not be read")
    return found or ["EXIF data"], turn if 1 <= turn <= 8 else 1


def small_exif(turn):
    return b"MM\0*\0\0\0\x08\0\x01" + struct.pack(">HHIHH", 0x0112, 3, 1, turn, 0) + b"\0\0\0\0"


def jpeg(d):
    out, i, found, turn, spot = bytearray(d[:2]), 2, [], 1, 2
    while True:
        while d[i:i + 2] == b"\xff\xff":
            i += 1
        if i + 1 >= len(d) or d[i] != 0xFF:
            raise ValueError("damaged JPEG")
        m = d[i + 1]
        if m == 0xD9:
            out += d[i:i + 2]
            if d[i + 2:].strip(b"\0"):
                found.append("extra data after the picture")
            break
        size = 2 + struct.unpack(">H", d[i + 2:i + 4])[0]
        seg, body = d[i:i + size], d[i + 4:i + size]
        i += size
        keep = not (0xE1 <= m <= 0xEF or m == 0xFE) or m == 0xEE or (m == 0xE2 and body.startswith(b"ICC_PROFILE"))
        if keep:
            out += seg
            if m == 0xE0:
                spot = len(out)
        elif m == 0xE1 and body.startswith(b"Exif\0\0"):
            more, turn = read_exif(body[6:])
            found += more
        else:
            found.append({0xE1: "editing history (XMP)", 0xED: "caption data (IPTC)", 0xFE: "comment",
                          0xE2: "second picture or depth map"}.get(m, "app data"))
        if m == 0xDA:
            j = i
            while not (d[j] == 0xFF and d[j + 1] != 0 and not 0xD0 <= d[j + 1] <= 0xD7):
                j += 1
                if j + 1 >= len(d):
                    raise ValueError("the JPEG is cut off")
            out += d[i:j]
            i = j
    if turn != 1:
        body = b"Exif\0\0" + small_exif(turn)
        out[spot:spot] = b"\xff\xe1" + struct.pack(">H", len(body) + 2) + body
    return bytes(out), found


def png(d):
    out, i, found, turn = bytearray(d[:8]), 8, [], 1
    while i < len(d):
        n, kind = struct.unpack(">I4s", d[i:i + 8])
        chunk = d[i:i + 12 + n]
        i += 12 + n
        if kind == b"eXIf":
            more, turn = read_exif(chunk[8:-4])
            found += more
        elif kind in (b"tEXt", b"zTXt", b"iTXt"):
            found.append("editing history (XMP)" if b"XML:com.adobe.xmp" in chunk else "text note")
        elif kind == b"tIME":
            found.append("date and time")
        else:
            if kind == b"IDAT" and turn != 1:
                body = b"eXIf" + small_exif(turn)
                out += struct.pack(">I", len(body) - 4) + body + struct.pack(">I", zlib.crc32(body))
                turn = 1
            out += chunk
        if kind == b"IEND":
            if d[i:]:
                found.append("extra data after the picture")
            break
    return bytes(out), found


def webp(d):
    out, i, found, turn = bytearray(), 12, [], 1
    end = 8 + struct.unpack("<I", d[4:8])[0]
    while i + 8 <= min(end, len(d)):
        kind, n = d[i:i + 4], struct.unpack("<I", d[i + 4:i + 8])[0]
        chunk = bytearray(d[i:i + 8 + n + n % 2])
        i += len(chunk)
        if kind == b"EXIF":
            more, turn = read_exif(bytes(chunk[14:] if chunk[8:14] == b"Exif\0\0" else chunk[8:]))
            found += more
        elif kind == b"XMP ":
            found.append("editing history (XMP)")
        else:
            if kind == b"VP8X":
                chunk[8] &= ~0x0C
            out += chunk
    if turn != 1 and out[:4] == b"VP8X":
        body = small_exif(turn)
        out[8] |= 0x08
        out += b"EXIF" + struct.pack("<I", len(body)) + body
    return b"RIFF" + struct.pack("<I", len(out) + 4) + b"WEBP" + bytes(out), found


def clean(d):
    if d[:2] == b"\xff\xd8":
        return jpeg(d)
    if d[:8] == b"\x89PNG\r\n\x1a\n":
        return png(d)
    if d[:4] == b"RIFF" and d[8:12] == b"WEBP":
        return webp(d)
    raise ValueError("HEIC photo: export it as JPEG first" if d[4:8] == b"ftyp" else "not a JPEG, PNG or WebP photo")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("path", type=Path)
    p.add_argument("-o", "--out", type=Path, default=Path("clean"), help="folder for the clean copies")
    p.add_argument("--check", action="store_true", help="only show what is there")
    a = p.parse_args()
    if not a.path.exists():
        sys.exit(f"error: {a.path} does not exist")
    folder = a.path.is_dir()
    files = sorted(f for f in a.path.rglob("*") if f.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp", ".heic")
                   and a.out.resolve() not in f.resolve().parents) if folder else [a.path]
    dirty = failed = 0
    for f in files:
        name = f.relative_to(a.path) if folder else Path(f.name)
        try:
            data, found = clean(f.read_bytes())
        except (ValueError, struct.error, IndexError) as e:
            print(f"{name}: skipped, {e if isinstance(e, ValueError) else 'the file is damaged'}")
            failed += 1
            continue
        dirty += bool(found)
        print(f"{name}: {', '.join(dict.fromkeys(found)) or 'nothing hidden'}")
        if not a.check:
            to = a.out / name
            if to.exists():
                print(f"  not written: {to} already exists")
                failed += 1
                continue
            to.parent.mkdir(parents=True, exist_ok=True)
            to.write_bytes(data)
    print(f"\n{len(files)} photos, {dirty} with hidden data" + ("" if a.check else f"; clean copies are in {a.out}") + (f"; {failed} not done" if failed else ""))
    sys.exit(1 if failed or (a.check and dirty) else 0)


if __name__ == "__main__":
    try:
        main()
    except UnicodeDecodeError:
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
