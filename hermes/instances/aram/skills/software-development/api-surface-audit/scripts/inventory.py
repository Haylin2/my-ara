#!/usr/bin/env python3
"""Inventory a Laravel app's HTTP surface, controller capabilities, Livewire
operations and API test volume. Stdlib only.

Usage:
  php artisan route:list --json > /tmp/routes.json
  inventory.py routes /tmp/routes.json [--filter api|web] [--json]
  inventory.py controllers app/Http/Controllers/Api [--json]
  inventory.py livewire resources/views/livewire [--json]
  inventory.py tests tests/Feature [--pattern Api] [--json]
"""

import argparse
import json
import os
import re
import sys

ANY_ABILITY = re.compile(r"CheckForAnyAbility:(.+)$")
ALL_ABILITY = re.compile(r"CheckAbilities:(.+)$")
PERM = re.compile(r"(?:RoleOrPermission|Permission)Middleware:(.+)$")
CONTROLLER_METHOD = re.compile(r"\n    (public|protected|private) function ")
PARAM = re.compile(r"\$request->(?:input|query|get|string|integer|boolean|float|date|filled|has)\(['\"]([A-Za-z0-9_]+)['\"]")
VALIDATED = re.compile(r"validated\(\)\[\s*['\"]([A-Za-z0-9_]+)")
PAGINATE = re.compile(r"paginate\(([^)]*)\)")
AUTHORIZE = re.compile(r"(?:->authorize\(|Gate::authorize\(|abort\()")
LIVEWIRE_MARKER = "return new class extends Component"
LS_METHOD = re.compile(r"\n\s*(?:public|protected) function ([A-Za-z0-9_]+)")
LS_PROP = re.compile(r"\n\s*public\s+(?!function)(?:\??[A-Za-z_\\][A-Za-z0-9_\\|?]*)\s+\$(%s)" % "[A-Za-z0-9_]+")

def emit(rows, as_json, render):
    if as_json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
        return
    for row in rows:
        print(render(row))

def cmd_routes(args):
    data = json.load(open(args.path))
    rows = []
    for r in data:
        uri = r.get("uri", "")
        if args.filter == "api" and not uri.startswith("api/"):
            continue
        if args.filter == "web" and uri.startswith("api/"):
            continue
        any_ab, all_ab, perms = [], [], []
        for mw in r.get("middleware") or []:
            if m := ANY_ABILITY.search(mw):
                any_ab += [a for a in m.group(1).split(",") if a]
            elif m := ALL_ABILITY.search(mw):
                all_ab += [a for a in m.group(1).split(",") if a]
            elif m := PERM.search(mw):
                perms.append(m.group(1))
        rows.append({
            "method": r.get("method", "").replace("|HEAD", ""),
            "uri": uri,
            "name": r.get("name"),
            "action": (r.get("action") or "").split("\\")[-1],
            "ability_any": any_ab,
            "ability_all": all_ab,
            "permissions": perms,
        })
    render = lambda x: "{m:12} {u:58} {a:24} any={ay} all={al} perm={p}".format(
        m=x["method"], u=x["uri"], a=x["action"], ay=x["ability_any"], al=x["ability_all"], p=x["permissions"])
    emit(rows, args.json, render)
    print("# %d routes" % len(rows), file=sys.stderr)

def controller_summary(path):
    src = open(path, encoding="utf-8").read()
    parts = CONTROLLER_METHOD.split(src)
    out = []
    for i in range(1, len(parts), 2):
        visibility, body = parts[i], parts[i + 1]
        name = body.split("(")[0].strip()
        signature = body.split("{")[0].strip().replace("\n", " ")
        params, validated = [], []
        for m in PARAM.finditer(body):
            if m.group(1) not in params:
                params.append(m.group(1))
        for m in VALIDATED.finditer(body):
            if m.group(1) not in validated:
                validated.append(m.group(1))
        page = PAGINATE.search(body)
        out.append({
            "visibility": visibility,
            "method": name,
            "signature": signature[:140],
            "params": params,
            "validated": validated,
            "paginate": page.group(1).strip() if page else None,
            "authorizes": bool(AUTHORIZE.search(body)),
        })
    return out

def cmd_controllers(args):
    rows = []
    for root, _dirs, files in os.walk(args.path):
        for f in sorted(files):
            if not f.endswith(".php"):
                continue
            p = os.path.join(root, f)
            methods = controller_summary(p)
            if methods:
                rows.append({"file": p, "methods": methods})

    def render(row):
        lines = ["=" * 70, row["file"]]
        for m in row["methods"]:
            extra = []
            if m["params"]:
                extra.append("params=" + ",".join(m["params"]))
            if m["validated"]:
                extra.append("validated=" + ",".join(m["validated"]))
            if m["paginate"]:
                extra.append("paginate=" + m["paginate"])
            if m["authorizes"]:
                extra.append("authz")
            lines.append("  %s %s" % (m["visibility"], m["signature"]))
            if extra:
                lines.append("      -> " + "; ".join(extra))
        return "\n".join(lines)

    emit(rows, args.json, render)
    print("# %d controller files" % len(rows), file=sys.stderr)

def cmd_livewire(args):
    rows = []
    for root, _dirs, files in os.walk(args.path):
        for f in sorted(files):
            if not f.endswith(".blade.php"):
                continue
            p = os.path.join(root, f)
            src = open(p, encoding="utf-8").read()
            if LIVEWIRE_MARKER not in src:
                continue
            rows.append({
                "file": p,
                "lines": src.count("\n") + 1,
                "methods": LS_METHOD.findall(src),
                "props": LS_PROP.findall(src),
            })
    render = lambda x: "{f} ({n} lines)\n   methods: {m}\n   props: {p}".format(
        f=x["file"], n=x["lines"], m=", ".join(x["methods"]), p=", ".join(x["props"][:25]))
    emit(rows, args.json, render)
    print("# %d Livewire components" % len(rows), file=sys.stderr)

def cmd_tests(args):
    rows = []
    for root, _dirs, files in os.walk(args.path):
        for f in sorted(files):
            if not f.endswith(".php"):
                continue
            if args.pattern and args.pattern.lower() not in f.lower():
                continue
            src = open(os.path.join(root, f), encoding="utf-8").read()
            n = len(re.findall(r"public function test", src)) + len(re.findall(r"^\s*(?:test|it)\(", src, re.M))
            rows.append({"file": os.path.join(root, f), "tests": n})
    total = sum(r["tests"] for r in rows)
    render = lambda x: "%5d  %s" % (x["tests"], x["file"])
    emit(rows, args.json, render)
    print("# %d files, %d tests" % (len(rows), total), file=sys.stderr)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("routes")
    r.add_argument("path")
    r.add_argument("--filter", choices=["api", "web", "all"], default="all")
    r.add_argument("--json", action="store_true")
    r.set_defaults(func=cmd_routes)

    c = sub.add_parser("controllers")
    c.add_argument("path")
    c.add_argument("--json", action="store_true")
    c.set_defaults(func=cmd_controllers)

    l = sub.add_parser("livewire")
    l.add_argument("path")
    l.add_argument("--json", action="store_true")
    l.set_defaults(func=cmd_livewire)

    t = sub.add_parser("tests")
    t.add_argument("path")
    t.add_argument("--pattern", default=None)
    t.add_argument("--json", action="store_true")
    t.set_defaults(func=cmd_tests)

    args = ap.parse_args()
    args.func(args)

if __name__ == "__main__":
    main()
