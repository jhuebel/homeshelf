#!/usr/bin/env python3
"""Build the release zip that can be sideloaded on a Roku in developer mode.
   npm run package   ->   out/homeshelf-<version>.zip

The zip holds only what the app needs: nothing from .env, no dev.json, no tests."""
import hashlib, re, subprocess, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STAGING = ROOT / "out" / "staging"


def version():
    text = (ROOT / "src" / "manifest").read_text()
    parts = [re.search(rf"^{key}=(\d+)", text, re.M).group(1) for key in ("major_version", "minor_version", "build_version")]
    return ".".join(parts)


def main():
    subprocess.run(["npm", "run", "-s", "build"], cwd=ROOT, check=True)
    name = f"homeshelf-{version()}.zip"
    target = ROOT / "out" / name
    forbidden = [p for p in STAGING.rglob("*") if p.name in ("dev.json", ".env") or p.suffix == ".map"]
    if forbidden:
        sys.exit("Refusing to package: " + ", ".join(str(p.relative_to(STAGING)) for p in forbidden))
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(STAGING.rglob("*")):
            if path.is_file():
                info = zipfile.ZipInfo(str(path.relative_to(STAGING)), date_time=(2026, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                zf.writestr(info, path.read_bytes())
    digest = hashlib.sha256(target.read_bytes()).hexdigest()
    print(f"{target.relative_to(ROOT)}  {target.stat().st_size // 1024} KB\nsha256 {digest}")


if __name__ == "__main__":
    main()
