#!/usr/bin/env bash
# Rename the app inside an -=S=- IPA so FlareStore's install link works.
# Usage: patch_ipa.sh <in.ipa> <out.ipa> [display-name]
set -euo pipefail
IN=$(realpath -- "$1"); OUT=$(realpath -m -- "$2"); NAME=${3:-Blender}
WORK=$(mktemp -d)
trap 'rm -rf -- "$WORK"' EXIT
cp -- "$IN" "$OUT"

PLIST=$(unzip -Z1 "$OUT" | grep -E '^Payload/[^/]+\.app/Info\.plist$' | head -1)
[ -n "$PLIST" ] || { echo "No app Info.plist found" >&2; exit 1; }
( cd "$WORK" && unzip -q "$OUT" "$PLIST" )

python3 -I - "$WORK/$PLIST" "$NAME" <<'PY'
import plistlib, sys
path, name = sys.argv[1], sys.argv[2]
with open(path, 'rb') as f:
    raw = f.read()
fmt = plistlib.FMT_BINARY if raw.startswith(b'bplist') else plistlib.FMT_XML
d = plistlib.loads(raw)
print('CFBundleDisplayName:', repr(d.get('CFBundleDisplayName')), '->', repr(name))
d['CFBundleDisplayName'] = name
with open(path, 'wb') as f:
    plistlib.dump(d, f, fmt=fmt)
PY

( cd "$WORK" && zip -q "$OUT" "$PLIST" )

# Old builds shipped unsignable object files (python.o); drop any that appear.
OBJS=$(unzip -Z1 "$OUT" | grep -E '^Payload/.*\.o$' || true)
if [ -n "$OBJS" ]; then
  echo "Removing object files:"; echo "$OBJS"
  printf '%s\n' "$OBJS" | zip -q -d "$OUT" -@
fi

unzip -tq "$OUT"
unzip -p "$OUT" "$PLIST" | python3 -I -c "import plistlib,sys; d=plistlib.loads(sys.stdin.buffer.read()); print('VERIFY', d['CFBundleDisplayName'], d.get('CFBundleShortVersionString'), d.get('CFBundleVersion'), d.get('MinimumOSVersion'))"
