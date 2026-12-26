#!/usr/bin/env python3
"""List the changes between two OpenAPI files that break existing apps.

  python openapi_diff.py old.json new.json
"""
import argparse
import json
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
METHODS = ("get", "post", "put", "patch", "delete", "head", "options")


def load(path):
    text = open(path, encoding="utf-8-sig").read()
    try:
        return json.loads(text)
    except ValueError:
        try:
            import yaml
            doc = yaml.safe_load(text)
        except ImportError:
            sys.exit(f"error: {path} is not JSON. For YAML run: pip install pyyaml")
        except yaml.YAMLError as e:
            sys.exit(f"error: cannot read {path}: {e}")
    if not isinstance(doc, dict):
        sys.exit(f"error: {path} is not an OpenAPI file")
    return doc


class Diff:
    def __init__(self, old, new):
        self.old, self.new, self.breaks, self.risks, self.added = old, new, [], [], []

    def find(self, doc, x):
        for _ in range(20):
            if not (isinstance(x, dict) and "$ref" in x):
                break
            x, parts = doc, x["$ref"].lstrip("#/").split("/")
            for p in parts:
                x = x.get(p.replace("~1", "/").replace("~0", "~"), {}) if isinstance(x, dict) else {}
        return x if isinstance(x, dict) else {}

    def flat(self, doc, s, depth=0):
        """A schema with allOf merged in."""
        s = dict(self.find(doc, s))
        for part in s.pop("allOf", []) if depth < 8 else []:
            part = self.flat(doc, part, depth + 1)
            s = {**part, **s, "properties": {**part.get("properties", {}), **s.get("properties", {})}, "required": [*part.get("required", []), *s.get("required", [])]}
        return s

    def schema(self, a, b, where, sent, seen=()):
        """sent: the app sends this data. Otherwise it receives it."""
        key = (json.dumps(a, sort_keys=True), json.dumps(b, sort_keys=True))
        if key in seen or len(seen) > 12:
            return
        seen = (*seen, key)
        a, b = self.flat(self.old, a), self.flat(self.new, b)
        kinds = lambda s: {x for x in (s.get("type") if isinstance(s.get("type"), list) else [s.get("type")]) if x and x != "null"}
        empty = lambda s: s.get("nullable", False) or "null" in (s.get("type") if isinstance(s.get("type"), list) else [])
        ka, kb = kinds(a), kinds(b)
        if ka and kb and ka != kb:
            wider = ka <= kb or (ka == {"integer"} and kb == {"number"})
            narrower = kb <= ka or (kb == {"integer"} and ka == {"number"})
            if not (wider if sent else narrower):
                self.breaks.append(f"{where}: type changed from {'/'.join(sorted(ka))} to {'/'.join(sorted(kb))}")
                return
        elif a.get("format") != b.get("format") and a.get("format") and b.get("format"):
            self.risks.append(f"{where}: format changed from {a['format']} to {b['format']}")
        if empty(a) and not empty(b) and sent and b:
            self.breaks.append(f"{where}: null is no longer accepted")
        if empty(b) and not empty(a) and not sent and a:
            self.breaks.append(f"{where}: can now be null")
        ea, eb = a.get("enum"), b.get("enum")
        if eb and sent and (not ea or set(map(str, ea)) - set(map(str, eb))):
            gone = sorted(set(map(str, ea or [])) - set(map(str, eb)))
            self.breaks.append(f"{where}: " + (f"no longer accepts {', '.join(gone)}" if gone else f"now accepts only {', '.join(map(str, eb))}"))
        if ea and not sent:
            more = sorted(set(map(str, eb or [])) - set(map(str, ea)))
            if more:
                self.risks.append(f"{where}: can now also be {', '.join(more)}")
        if sent:
            for k, worse in (("maxLength", lambda x, y: y < x), ("maximum", lambda x, y: y < x), ("maxItems", lambda x, y: y < x), ("minLength", lambda x, y: y > x), ("minimum", lambda x, y: y > x), ("minItems", lambda x, y: y > x)):
                if k in b and (worse(a[k], b[k]) if k in a else not (k.startswith("min") and b[k] == 0)):
                    self.breaks.append(f"{where}: {k} is now {b[k]}" + (f", it was {a[k]}" if k in a else ""))
            if b.get("pattern") and b.get("pattern") != a.get("pattern"):
                self.risks.append(f"{where}: must now match the pattern {b['pattern']}")
        pa, pb = a.get("properties", {}), b.get("properties", {})
        ra, rb = set(a.get("required", [])), set(b.get("required", []))
        for k in pa:
            if k not in pb:
                if not sent:
                    self.breaks.append(f"{where}.{k}: removed")
                elif b.get("additionalProperties") is False:
                    self.breaks.append(f"{where}.{k}: no longer accepted")
                else:
                    self.risks.append(f"{where}.{k}: is now ignored")
            else:
                if sent and k in rb - ra:
                    self.breaks.append(f"{where}.{k}: is now required")
                if not sent and k in ra - rb:
                    self.breaks.append(f"{where}.{k}: may now be missing")
                self.schema(pa[k], pb[k], f"{where}.{k}", sent, seen)
        for k in pb:
            if k not in pa and sent and k in rb and (pa or ka == {"object"}):
                self.breaks.append(f"{where}.{k}: new required field")
        if "items" in a and "items" in b:
            self.schema(a["items"], b["items"], f"{where}[]", sent, seen)

    def params(self, doc, path, op):
        out = {}
        for x in [*path.get("parameters", []), *op.get("parameters", [])]:
            x = self.find(doc, x)
            name = x.get("name", "").lower() if x.get("in") == "header" else x.get("name")
            out[(x.get("in"), name)] = x
        return out

    def operation(self, name, pa, a, pb, b):
        xa, xb = self.params(self.old, pa, a), self.params(self.new, pb, b)
        typed = lambda x: x.get("schema") or {k: v for k, v in x.items() if k in ("type", "format", "enum", "items", "maximum", "minimum", "maxLength", "minLength", "pattern")}
        for k, x in xb.items():
            if k[0] in ("path", "body"):
                continue
            if x.get("required") and not xa.get(k, {}).get("required"):
                self.breaks.append(f"{name}: {k[0]} parameter {k[1]} is {'now' if k in xa else 'new and'} required")
        for k, x in xa.items():
            if k in xb:
                self.schema(typed(x), typed(xb[k]), f"{name}: {k[0]} {k[1]}", True)
            elif k[0] != "path":
                self.risks.append(f"{name}: {k[0]} parameter {k[1]} is gone and will be ignored")
        ba, bb = self.find(self.old, a.get("requestBody", {})), self.find(self.new, b.get("requestBody", {}))
        if bb.get("required") and not ba.get("required"):
            self.breaks.append(f"{name}: a request body is now required")
        for kind, x in ba.get("content", {}).items():
            if kind in bb.get("content", {}):
                self.schema(x.get("schema", {}), bb["content"][kind].get("schema", {}), f"{name}: request", True)
            elif bb:
                self.breaks.append(f"{name}: no longer accepts {kind}")
        ra, rb = a.get("responses", {}), b.get("responses", {})
        for code in map(str, ra):
            if code not in map(str, rb):
                if code.startswith("2"):
                    self.breaks.append(f"{name}: no longer answers with {code}")
                continue
            x, y = self.find(self.old, ra[code]), self.find(self.new, rb[code])
            old_kinds = x.get("content", {"": {"schema": x["schema"]}} if "schema" in x else {})
            new_kinds = y.get("content", {"": {"schema": y["schema"]}} if "schema" in y else {})
            for kind, s in old_kinds.items():
                if kind in new_kinds:
                    self.schema(s.get("schema", {}), new_kinds[kind].get("schema", {}), f"{name}: response {code}", False)
                else:
                    self.breaks.append(f"{name}: response {code} no longer has {kind or 'a body'}")
        sa, sb = a.get("security", self.old.get("security", [])), b.get("security", self.new.get("security", []))
        if sb and {} not in sb and (not sa or {} in sa):
            self.breaks.append(f"{name}: now needs a login")
        if b.get("deprecated") and not a.get("deprecated"):
            self.risks.append(f"{name}: is marked as deprecated")

    def run(self):
        ops = lambda doc: {(m, re.sub(r"\{[^}]*\}", "{}", path)): (path, self.find(doc, item), item[m]) for path, item in doc.get("paths", {}).items() for m in METHODS if m in self.find(doc, item) and m in item}
        a, b = ops(self.old), ops(self.new)
        for k, (path, item, op) in a.items():
            if k not in b:
                self.breaks.append(f"{k[0].upper()} {path}: removed" + (" (it was marked as deprecated)" if op.get("deprecated") else ""))
            else:
                self.operation(f"{k[0].upper()} {path}", item, op, b[k][1], b[k][2])
        self.added = [f"{k[0].upper()} {v[0]}" for k, v in b.items() if k not in a]
        return len(a)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("old")
    p.add_argument("new")
    a = p.parse_args()
    d = Diff(load(a.old), load(a.new))
    if "paths" not in d.old or "paths" not in d.new:
        sys.exit("error: both files need a 'paths' section")
    n = d.run()
    if not n and not d.breaks and not d.added:
        sys.exit("error: the files name no endpoints, so there is nothing to compare. Is 'paths' in another file?")
    breaks, risks = list(dict.fromkeys(d.breaks)), list(dict.fromkeys(d.risks))
    print(f"{n} endpoints compared: {len(breaks)} changes break apps, {len(risks)} are a risk, {len(d.added)} new endpoints\n")
    print("\n".join([f"BREAKS  {x}" for x in breaks] + [f"RISK    {x}" for x in risks] + [f"new     {x}" for x in d.added]) or "No differences that matter to apps.")
    sys.exit(1 if breaks else 0)


if __name__ == "__main__":
    try:
        main()
    except UnicodeDecodeError:
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
