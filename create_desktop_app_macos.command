#!/bin/bash
# Sales Engineering Insights - cria um app de verdade no macOS (pasta .app)
# Uso: dois cliques neste arquivo. O app vai para ~/Applications.
set -e
cd "$(dirname "$0")"
HERE="$(pwd)"
ok(){ printf '\033[32mOK\033[0m  %s\n' "$1"; }
die(){ printf '\033[31mERRO\033[0m %s\n' "$1"; read -n 1 -s -r -p "Pressione uma tecla para fechar…"; exit 1; }

[ -f "$HERE/sei_desktop.py" ] || die "sei_desktop.py não está nesta pasta."
command -v python3 >/dev/null 2>&1 || die "python3 não encontrado. Rode antes o instalador do macOS."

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

ok "App criado em: $APPDIR"
echo "      Abra pelo Launchpad ou pelo Finder em Aplicativos (pasta do usuário)."
echo "      Para fixar no Dock: abra o app, botão direito no ícone do Dock › Opções › Manter no Dock."
echo
read -n 1 -s -r -p "Pressione uma tecla para fechar…"; echo
