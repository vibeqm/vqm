#!/usr/bin/env python3
"""Keep the plugin's copy of vibeqm-check equal to the published npm package.

The skills run this copy, so nothing is downloaded when a person uses the plugin.
The version and the package's sha512 come from package-lock.json.

  python3 tools/bundle_tool.py           write the copy from the npm package
  python3 tools/bundle_tool.py --check   download the package and compare (CI)

Every file of the package is copied unchanged except README.md, which is left out.
"""
import base64
import hashlib
import io
import json
import shutil
import sys
import tarfile
import urllib.request
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent.parent
DEST = ROOT / "plugins/vibeqm/skills/assess/vibeqm-check"
LEFT_OUT = {"README.md"}


def published():
    """The package's files, {relative path: bytes}, after checking its sha512."""
    lock = json.loads((ROOT / "package-lock.json").read_text())["packages"]["node_modules/vibeqm-check"]
    url = lock["resolved"]
    if not url.startswith("https://registry.npmjs.org/vibeqm-check/-/"):
        sys.exit(f"✗ package-lock.json: unexpected address {url}")
    with urllib.request.urlopen(url, timeout=30) as r:
        raw = r.read()
    if "sha512-" + base64.b64encode(hashlib.sha512(raw).digest()).decode() != lock["integrity"]:
        sys.exit(f"✗ {url} does not match the sha512 in package-lock.json")
    files = {}
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as tar:
        for m in tar.getmembers():
            path = PurePosixPath(m.name)
            if m.isdir():
                continue
            if not m.isfile() or path.is_absolute() or ".." in path.parts or path.parts[0] != "package":
                sys.exit(f"✗ unexpected entry in the package: {m.name}")
            rel = str(PurePosixPath(*path.parts[1:]))
            if rel not in LEFT_OUT:
                files[rel] = tar.extractfile(m).read()
    return lock["version"], files


def main():
    version, files = published()
    if "--check" in sys.argv[1:]:
        ours = {p.relative_to(DEST).as_posix(): p.read_bytes() for p in DEST.rglob("*") if p.is_file()}
        bad = sorted(f for f in files.keys() | ours.keys() if files.get(f) != ours.get(f))
        for f in bad:
            print(f"✗ {f}: differs from vibeqm-check {version} on npm")
        if bad:
            sys.exit(1)
        print(f"✓ the plugin's copy equals vibeqm-check {version} on npm ({len(files)} files)")
        return
    if DEST.exists():
        shutil.rmtree(DEST)
    for rel, body in files.items():
        out = DEST / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(body)
    print(f"✓ wrote vibeqm-check {version} ({len(files)} files) to {DEST.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
