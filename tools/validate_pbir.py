"""Validate generated PBIR JSON files against Microsoft's published JSON schemas (fetched from GitHub)."""
import json, sys, urllib.request
from pathlib import Path
from jsonschema import Draft7Validator, Draft202012Validator
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT7

CACHE = Path("/tmp/schemas/cache"); CACHE.mkdir(parents=True, exist_ok=True)

def fetch(uri):
    url = uri.split("#")[0].replace("https://developer.microsoft.com/json-schemas/", "https://raw.githubusercontent.com/microsoft/json-schemas/main/")
    f = CACHE / (url.replace("/", "_").replace(":", ""))
    if not f.exists():
        f.write_bytes(urllib.request.urlopen(url).read())
    return Resource.from_contents(json.loads(f.read_text(encoding="utf-8")), default_specification=DRAFT7)

registry = Registry(retrieve=fetch)
root = Path(sys.argv[1]); errors = 0; n = 0
for p in sorted(root.rglob("*.json")):
    doc = json.loads(p.read_text(encoding="utf-8"))
    if "$schema" not in doc: continue
    schema = fetch(doc["$schema"]).contents
    V = Draft202012Validator if "2020-12" in schema.get("$schema", "") else Draft7Validator
    errs = list(V(schema, registry=registry).iter_errors(doc)); n += 1
    for e in errs[:3]:
        errors += 1; print(f"{p.relative_to(root)}: {'/'.join(map(str, e.absolute_path))}: {e.message[:200]}")
print(f"validated {n} files, {errors} errors"); sys.exit(1 if errors else 0)
