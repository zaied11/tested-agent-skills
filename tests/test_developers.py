import json
import re
import subprocess

from test_everyday import load


def test_palette(run):
    m = load("brand-palette-maker/scripts/palette.py")
    r = __import__("random").Random(5)
    for c in [(15, 118, 110), (255, 221, 0), (0, 0, 0), (255, 255, 255), (128, 128, 128)] + [tuple(r.randrange(256) for _ in range(3)) for _ in range(150)]:
        steps, home = m.scale(c)
        assert steps[home] == c
        light = [m.luminance(steps[s]) for s in sorted(steps)]
        assert all(x > y for x, y in zip(light, light[1:])), (c, steps)
        for t in m.roles(steps, home).values():
            assert m.ratio(t["primary"], t["on-primary"]) >= 4.5 and m.ratio(t["soft"], t["on-soft"]) >= 4.5 and m.ratio(t["link"], t["background"]) >= 4.5, (c, t)
    assert "--teal-700:" in run("brand-palette-maker/palette.py", "#0f766e", "--css", "--name", "teal", ok=0)[1]
    assert "static const onPrimary = Color(0xFF" in run("brand-palette-maker/palette.py", "0f766e", "--flutter", ok=0)[1]
    assert json.loads(run("brand-palette-maker/palette.py", "#0f766e", "--json", ok=0)[1])["light"]["primary"]


def test_env(run):
    files = {
        ".env": "API_KEY=changeme\nDB_URL='postgres://u:p@h/db' # x\nOLD=1\nEMPTY=\nOLD=2\n",
        ".env.example": "DB_URL=postgres://user:pass@localhost/db\nEXTRA=1\nJWT_SECRET=k3J9x0Qw7Lm2Zt8Vb5Nc\n",
        "src/a.ts": "const a = process.env.API_KEY, b = import.meta.env.VITE_X;\n", "b.py": "import os\nos.environ['DB_URL']; os.getenv('PORT', 1)\n",
        "docker-compose.yml": "x: ${REDIS_URL:-redis}\n", "node_modules/z.js": "process.env.NOPE",
    }
    for name, text in files.items():
        (run.dir / name).parent.mkdir(parents=True, exist_ok=True)
        (run.dir / name).write_text(text)
    subprocess.run("git init -q . && git add -A", shell=True, cwd=run.dir, check=True)
    _, out = run("env-file-check/env_check.py", ".", ok=1)
    for x in (".env is tracked by git", "API_KEY still has a placeholder", "EMPTY is empty", "OLD is set twice", "VITE_X is read by src/a.ts:1 but is in no .env", "REDIS_URL is read by docker-compose.yml:1",
              "PORT is read by b.py:2", "EXTRA is in the example but not in .env", "JWT_SECRET looks like a real secret", "OLD is never read"):
        assert x in out, (x, out)
    assert "NOPE" not in out and "changeme" not in out and "k3J9" not in out and "postgres://" not in out


def test_cron(run):
    s = "cron-explainer/cron.py"
    _, out = run(s, "*/15 9-17 * * mon-fri", "--tz", "Europe/Berlin", "--from", "2027-03-26T17:40", "--count", 3, ok=0)
    assert "every 15 minutes, from 09:00 to 17:59, on Monday to Friday" in out and "Fri 2027-03-26 17:45   (16:45 UTC)" in out and "Mon 2027-03-29 09:00   (07:00 UTC)" in out
    _, out = run(s, "0 9 13 * 5", "--from", "2027-01-01", ok=0)
    assert "on day 13 of the month OR on Friday" in out and "EITHER" in out and "Fri 2027-01-01 09:00" in out and "Wed 2027-01-13 09:00" in out
    _, out = run(s, "30 2 * * *", "--tz", "America/New_York", "--from", "2027-03-13", "--count", 2, ok=0)
    assert "Sat 2027-03-13 02:30" in out and "Mon 2027-03-15 02:30" in out and "2027-03-14 the clocks jump over" in out
    assert "never runs" in run(s, "0 0 30 2 *", ok=1)[1] and "not standard cron" in run(s, "0 0 0 * * ?", ok=1)[1]
    assert "does not fit" in run(s, "61 * * * *", ok=1)[1] and "*/7 does not divide 60" in run(s, "*/7 * * * *", ok=0)[1]


def test_regex(run):
    s = "regex-tester/regex_test.py"
    _, out = run(s, r"^(?P<y>\d{4})-\d{2}$", "--yes", "2026-12", "--no", "26-12", "2026-123", ok=0)
    assert "3 examples, 0 wrong" in out and "y='2026'" in out and "(?<name>...)" in out and "[0-9]" in out
    _, out = run(s, r"\d+", "--yes", "12", "--no", "a1", ok=1)
    assert "WRONG - 'a1': matches only '1'" in out and "not anchored" in out
    for bad in (r"^(a+)+$", r"^([a-z]+\s?)*$", r"^(a|aa)+$", r"(x+x+)+y"):
        assert "can hang" in run(s, bad, "--yes", "abc", ok=1)[1], bad
    for good in (r"^[a-z]+$", r"^[\w.+-]+@[\w-]+(\.[\w-]+)+$", r"^\d{1,3}(,\d{3})*(\.\d+)?$"):
        assert "hang" not in run(s, good, "--no", "", ok=None)[1], good
    assert "not valid at position 0" in run(s, "(", "--yes", "a", ok=1)[1]


def api(**change):
    user = {"type": "object", "required": ["id", "name"], "properties": {"id": {"type": "integer"}, "name": {"type": "string"}, "role": {"type": "string", "enum": ["a", "b"]}, "boss": {"$ref": "#/components/schemas/User"}}}
    doc = {"openapi": "3.0.0", "paths": {
        "/users/{id}": {"parameters": [{"name": "id", "in": "path", "required": True, "schema": {"type": "string"}}],
                        "get": {"parameters": [{"name": "full", "in": "query", "schema": {"type": "boolean"}}], "responses": {"200": {"description": "", "content": {"application/json": {"schema": {"$ref": "#/components/schemas/User"}}}}}}},
        "/users": {"post": {"requestBody": {"content": {"application/json": {"schema": {"type": "object", "required": ["name"], "properties": {"name": {"type": "string", "maxLength": 80}, "nick": {"type": "string"}}}}}}, "responses": {"201": {"description": ""}}}},
        "/old": {"get": {"responses": {"200": {"description": ""}}}}}, "components": {"schemas": {"User": user}}}
    return doc


def test_openapi(run):
    old, new = api(), api()
    s = "openapi-breaking-changes/openapi_diff.py"
    new["paths"]["/new"] = new["paths"]["/old"]
    new["paths"]["/users/{userId}"] = new["paths"].pop("/users/{id}")
    new["paths"]["/users/{userId}"]["parameters"][0]["name"] = "userId"
    dump = lambda **d: {f"{k}.json": json.dumps(v) for k, v in d.items()}
    assert "0 changes break apps, 0 are a risk, 1 new" in run(s, "o.json", "n.json", ok=0, files=dump(o=old, n=new))[1]
    u, body = new["components"]["schemas"]["User"], new["paths"]["/users"]["post"]["requestBody"]["content"]["application/json"]["schema"]
    del new["paths"]["/old"], u["properties"]["name"]
    u["properties"]["role"]["enum"].append("c")
    u["properties"]["id"]["type"] = "string"
    body["required"].append("email")
    body["properties"].update(email={"type": "string"}, name={"type": "string", "maxLength": 40})
    new["paths"]["/users/{userId}"]["get"]["parameters"].append({"name": "org", "in": "query", "required": True, "schema": {"type": "string"}})
    new["security"] = [{"key": []}]
    _, out = run(s, "o.json", "n.json", ok=1, files=dump(o=old, n=new))
    for x in ("GET /old: removed", "response 200.name: removed", "response 200.id: type changed from integer to string", "RISK    GET /users/{id}: response 200.role: can now also be c",
              "request.email: new required field", "request.name: maxLength is now 40, it was 80", "query parameter org is new and required", "POST /users: now needs a login"):
        assert x in out, (x, out)


def test_migrations(run):
    sql = """-- DROP TABLE nothing;
CREATE TABLE fresh (id int);
CREATE INDEX a ON fresh (id);
ALTER TABLE fresh ADD CONSTRAINT c CHECK (id > 0);
CREATE INDEX b ON users (email);
ALTER TABLE "public"."users" ADD COLUMN age int NOT NULL;
ALTER TABLE users ADD COLUMN ok boolean NOT NULL DEFAULT false;
ALTER TABLE users ADD COLUMN nick text;
ALTER TABLE users ALTER COLUMN id TYPE bigint;
ALTER TABLE users DROP COLUMN old;
ALTER TABLE users ADD CONSTRAINT f FOREIGN KEY (a) REFERENCES b (id);
ALTER TABLE users ADD CONSTRAINT g FOREIGN KEY (a) REFERENCES b (id) NOT VALID;
UPDATE users SET a = 'x; DROP TABLE y';
DELETE FROM users WHERE id = 1;
ALTER TABLE users RENAME COLUMN a TO b;
BEGIN;
CREATE INDEX CONCURRENTLY z ON users (b);
COMMIT;
CREATE FUNCTION f() RETURNS void AS $$ BEGIN DELETE FROM users; END $$ LANGUAGE plpgsql;
"""
    _, out = run("migration-risk-check/migration_check.py", "m", ok=1, files={"m/1.sql": sql, "m/2.sql": "CREATE INDEX CONCURRENTLY q ON users (b);\n"})
    assert re.findall(r"line (\d+)  (\w+)", out) == [("5", "LOCK"), ("6", "FAIL"), ("9", "LOCK"), ("10", "DATA"), ("11", "LOCK"), ("13", "DATA"), ("15", "APP"), ("17", "FAIL")], out
    assert "lock_timeout" in out and "2 files, 8 risky statements" in out


def test_logs(run):
    lines = [f"2026-12-26 {h:02}:{m:02}:01,123 INFO request {h * m} from 10.0.0.{m} took {m}ms" for h in range(10, 16) for m in range(0, 60, 5)]
    lines += [f"2026-12-26 11:0{m}:02 WARN slow query for a{m}@x.com" for m in range(3)]
    lines += [f"2026-12-26 14:3{m}:02 ERROR db timeout id=3f2a9c1e-5b7d-4e8a-9c21-7d4e5f6a8b9{m}\n  at foo (bar.js:1)\n  at baz" for m in range(4)]
    _, out = run("log-summary/log_summary.py", "a.log", "--since", "2026-12-26 14:00", ok=0, files={"a.log": "\n".join(sorted(lines))})
    assert "79 messages of 3 kinds, 2026-12-26 10:00:01 to 2026-12-26 15:55:01" in out
    assert "NEW 4x  ERROR db timeout id=<id>  [12-26 14:30 to 12-26 14:33]" in out and "3x  WARN slow query for <email>" in out and "72x  INFO request <n> from <ip> took <n>ms" in out
    _, out = run("log-summary/log_summary.py", "a.log", "--around", "db timeout", ok=0)
    assert "<----" in out and "at foo" in out


def test_hidden_characters(run):
    bad = "ok = 1\nif user != \"admin\u202e\u2066// check\u2069\u2066\": pass\np\u0430ypal = 'a\u200bb'\nx\u00a0= 2\n"
    fine = "\ufeffمرحبا\u200f (abc) می\u200cخواهم 👨\u200d👩\u200d👧 5 µm Ελλάδα Москва 🏴\U000e0067\U000e0062\U000e007f\n"
    _, out = run("hidden-character-scan/scan_hidden.py", "d", ok=1, files={"d/a.py": bad, "d/b.txt": fine, "d/c.png": b"\x89PNG\0\0"})
    assert "2 text files, 5 dangerous and 2 odd" in out and "a.py:3:2  U+0430 CYRILLIC SMALL LETTER A hides in the word 'pаypal'" in out and "b.txt" not in out
    run("hidden-character-scan/scan_hidden.py", "d/a.py", "--clean", "c.py", ok=1)
    assert "x = 2" in (run.dir / "c.py").read_text(encoding="utf-8") and "'ab'" in (run.dir / "c.py").read_text(encoding="utf-8")


def test_a_direction_mark_does_not_excuse_itself(run):
    s = "hidden-character-scan/scan_hidden.py"
    assert "0 dangerous and 3 odd" in run(s, "a.txt", ok=1, files={"a.txt": "price\u200f 25\nname\u200f\u200f\n"})[1]
    assert "0 dangerous and 0 odd" in run(s, "b.txt", ok=0, files={"b.txt": "سعر\u200f 25\n"})[1]


def test_logs_in_json(run):
    s = "log-summary/log_summary.py"
    pino = "".join(json.dumps({"level": 50 if i % 3 == 0 else 30, "time": 1798300000000 + i * 1000, "msg": f"db timeout after {i}s" if i % 3 == 0 else f"user {i} logged in", "err": {"message": "gone"} if i % 3 == 0 else None}) + "\n" for i in range(30))
    docker = '{"log":"2026-12-26 14:03:11 ERROR pool is empty\\n","stream":"stderr","time":"2026-12-26T14:03:11.1Z"}\n{"MESSAGE":"disk full","PRIORITY":"3","__REALTIME_TIMESTAMP":"1798300000000000"}\nplain line\n'
    out = run(s, "a.log", "b.log", ok=0, files={"a.log": pino, "b.log": docker})[1]
    errors = out.split("\nERROR")[1].split("\n\n")[0]
    assert "10x  db timeout after <n>s | gone" in errors and "1x  ERROR pool is empty" in errors and "disk full" in errors and "20x  user <n> logged in" in out.split("\nother")[1] and "2026-12-26" in out


def test_hidden_characters_in_word_files(run):
    from test_docs import docx
    s = "hidden-character-scan/scan_hidden.py"
    out = run(s, "a.docx", "--clean", "b.docx", ok=1, files={"a.docx": docx("Hello\u200b world\u2009and pay\u202ement")})[1]
    assert "1 dangerous and 2 odd" in out
    out = run(s, "b.docx", ok=1)[1]
    assert "1 dangerous and 0 odd" in out


def test_nothing_to_compare_is_said(run):
    empty = json.dumps({"openapi": "3.0.0", "paths": {}})
    assert "name no endpoints" in run("openapi-breaking-changes/openapi_diff.py", "a.json", "a.json", ok=1, files={"a.json": empty})[1]
