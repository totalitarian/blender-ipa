"""Add a release to source.json (AltStore/SideStore/ESign-compatible repo for FlareStore).

Usage: update_source.py <ipa> <download_url> <upstream_tag> <date_iso>
"""
import json
import plistlib
import re
import sys
import zipfile
from pathlib import Path

REPO = "totalitarian/blender-ipa"
SOURCE = Path("source.json")
RAW = f"https://raw.githubusercontent.com/{REPO}/main"

ipa, url, tag, date = sys.argv[1:5]
size = Path(ipa).stat().st_size
with zipfile.ZipFile(ipa) as z:
    plist_name = next(n for n in z.namelist() if re.fullmatch(r"Payload/[^/]+\.app/Info\.plist", n))
    info = plistlib.loads(z.read(plist_name))

version = info.get("CFBundleShortVersionString", "0")
build = str(info.get("CFBundleVersion", "0"))
entry = {
    "version": version,
    "buildVersion": build,
    "date": date,
    "localizedDescription": f"Upstream arshlevon/-S- {tag}, renamed to Blender.",
    "downloadURL": url,
    "size": size,
    "minOSVersion": info.get("MinimumOSVersion", "17.0"),
}

src = json.loads(SOURCE.read_text()) if SOURCE.exists() else {
    "name": "Blender for iPad (-=S=- renamed)",
    "identifier": "io.github.totalitarian.blender-ipa",
    "sourceURL": f"{RAW}/source.json",
    "subtitle": "Unofficial mirror of arshlevon/-S- with an install-safe app name.",
    "apps": [],
    "news": [],
}
if not src["apps"]:
    src["apps"].append({
        "name": "Blender",
        "bundleIdentifier": info.get("CFBundleIdentifier", ""),
        "developerName": "arshlevon (unofficial mirror)",
        "subtitle": "Blender 5.3 for iPad",
        "localizedDescription": (
            "Unofficial mirror of the -=S=- Blender port (github.com/arshlevon/-S-). "
            "Only change: the app's display name is 'Blender', because '=' in the name "
            "breaks FlareStore's install link."
        ),
        "iconURL": f"{RAW}/icon.png",
        "tintColor": "#E87D0D",
        "category": "utilities",
        "appPermissions": {"entitlements": [], "privacy": {}},
        "versions": [],
    })
app = src["apps"][0]
app["versions"] = [v for v in app["versions"] if v.get("downloadURL") != url]
app["versions"].insert(0, entry)
# Legacy top-level fields for ESign/older parsers.
app.update({k: entry[k] for k in ("version", "downloadURL", "size")})
app["versionDate"] = date
app["versionDescription"] = entry["localizedDescription"]

SOURCE.write_text(json.dumps(src, indent=2) + "\n")
print(f"source.json: {version} ({build}) {tag} -> {url}")
