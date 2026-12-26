#!/usr/bin/env python3
"""Show what is written inside the QR code of a Saudi (ZATCA) e-invoice.

  python zatca_qr_read.py "ARVCb2JzIEJhc2..."        the text a QR scanner returns
  python zatca_qr_read.py "ARVCb2JzIEJhc2..." --json

Exit code: 0 readable, 1 not readable. It does not judge whether the invoice is correct or genuine.
Python 3.9+, no packages, no network.
"""
import argparse
import base64
import json
import sys

FIELDS = {1: "Seller name", 2: "VAT number", 3: "Time", 4: "Total with VAT", 5: "VAT", 6: "Invoice hash",
          7: "Signature", 8: "Public key", 9: "ZATCA stamp"}


def read(text):
    """[(tag, value)], or None when the text is not a readable invoice payload."""
    try:
        data = base64.b64decode("".join(text.split()), validate=True)
    except ValueError:
        return None
    fields, i = [], 0
    while i < len(data):
        if i + 2 > len(data) or data[i] not in FIELDS or i + 2 + data[i + 1] > len(data):
            return None
        fields.append((data[i], data[i + 2:i + 2 + data[i + 1]]))
        i += 2 + data[i + 1]
    try:
        return [(t, v.decode("utf-8") if t <= 5 else v.hex()) for t, v in fields] or None
    except UnicodeDecodeError:
        return None


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("payload")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    fields = read(a.payload)
    if a.json:
        print(json.dumps({"readable": fields is not None, "fields": [
            {"tag": t, "name": FIELDS[t], "value": v} for t, v in fields or []]}, ensure_ascii=False, indent=2))
    elif fields is None:
        print("Not readable. The payload is damaged or was not built the way ZATCA describes.")
    else:
        for t, v in fields:
            print(f"{FIELDS[t]:<15} {v if len(v) <= 60 else v[:57] + '...'}")
    return 0 if fields else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except UnicodeDecodeError:
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
