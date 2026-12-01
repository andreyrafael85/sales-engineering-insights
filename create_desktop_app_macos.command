#!/bin/bash
# Sales Engineering Insights - cria um app de verdade no macOS (pasta .app)
# Usage: double-click this file. The app is created in ~/Applications.
set -e
cd "$(dirname "$0")"
HERE="$(pwd)"
ok(){ printf '\033[32mOK\033[0m  %s\n' "$1"; }
die(){ printf '\033[31mERROR\033[0m %s\n' "$1"; read -n 1 -s -r -p "Press any key to close…"; exit 1; }

[ -f "$HERE/sei_desktop.py" ] || die "sei_desktop.py is not in this folder."
command -v python3 >/dev/null 2>&1 || die "python3 not found. Run the macOS setup script first."

NAME="Sales Engineering Insights"
APPDIR="$HOME/Applications/$NAME.app"
rm -rf "$APPDIR"
mkdir -p "$APPDIR/Contents/MacOS" "$APPDIR/Contents/Resources"
[ -f "$HERE/icon.icns" ] && cp "$HERE/icon.icns" "$APPDIR/Contents/Resources/icon.icns"

cat > "$APPDIR/Contents/Info.plist" << PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>CFBundleName</key><string>$NAME</string>
  <key>CFBundleDisplayName</key><string>$NAME</string>
  <key>CFBundleIdentifier</key><string>local.sales-engineering-insights</string>
  <key>CFBundleVersion</key><string>1.1.5</string>
  <key>CFBundleShortVersionString</key><string>1.1.5</string>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>CFBundleExecutable</key><string>run</string>
  <key>LSMinimumSystemVersion</key><string>11.0</string>
  <key>CFBundleIconFile</key><string>icon</string>
  <key>NSHighResolutionCapable</key><true/>
</dict></plist>
PLIST

cat > "$APPDIR/Contents/MacOS/run" << RUN
#!/bin/bash
cd "$HERE" || exit 1
export PATH="/usr/local/bin:/opt/homebrew/bin:\$HOME/.local/bin:\$PATH"
exec /usr/bin/env python3 "$HERE/sei_desktop.py" "\$@"
RUN
chmod +x "$APPDIR/Contents/MacOS/run"

ok "App created at: $APPDIR"
echo "      Open it from Launchpad, or from Finder under Applications (user folder)."
echo "      To keep it in the Dock: open the app, right-click its Dock icon > Options > Keep in Dock."
echo
read -n 1 -s -r -p "Press any key to close…"; echo
