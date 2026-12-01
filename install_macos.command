#!/bin/bash
# Sales Engineering Insights - macOS setup: Python 3, Salesforce CLI and sign-in
INSTANCE="$INSTANCE"; ALIAS="${SEI_ALIAS:-minhaorg}"

# URL da org vem do config.json (copie o config.example.json e edite)
CFG="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/config.json"
INSTANCE="$(python3 -c "import json;print(json.load(open('$CFG')).get('instanceUrl',''))" 2>/dev/null)"
case "$INSTANCE" in ""|*SUA-ORG*) echo "Crie o config.json a partir do config.example.json com a URL da sua org."; exit 1;; esac

cd "$(dirname "$0")"
ok()   { printf '\033[32m✓\033[0m %s\n' "$1"; }
info() { printf '• %s\n' "$1"; }
die()  { printf '\033[31m✗ %s\033[0m\n' "$1"; read -n 1 -s -r -p "Press any key to close…"; exit 1; }
echo "Sales Engineering Insights · macOS setup"; echo
# 1) Python 3 (ships with Apple's Command Line Tools)
if python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' 2>/dev/null; then ok "Python $(python3 -c 'import platform; print(platform.python_version())')"
else
  info "Installing Apple's Command Line Tools (they include Python 3). Confirm in the window that opens."
  xcode-select --install 2>/dev/null
  die "When the installation finishes, run this setup again. You can also install Python from https://www.python.org/downloads/macos/"
fi
# 2) Salesforce CLI
export PATH="/usr/local/bin:/usr/local/sf/bin:$PATH"
if command -v sf >/dev/null 2>&1; then ok "Salesforce CLI found: $(sf --version | head -1)"
else
  if [ "$(uname -m)" = "arm64" ]; then PKG="sf-arm64.pkg"; else PKG="sf-x64.pkg"; fi
  URL="https://developer.salesforce.com/media/salesforce-cli/sf/channels/stable/$PKG"
  info "Downloading the official Salesforce CLI installer ($PKG)…"
  curl -fsSL "$URL" -o "/tmp/$PKG" || die "Could not download $URL (proxy?). Download it from https://developer.salesforce.com/tools/salesforcecli and run this setup again."
  info "Opening the installer: follow the screens (it may ask for your Mac password)."
  open -W "/tmp/$PKG"
  command -v sf >/dev/null 2>&1 || die "The sf command is not available yet. Close Terminal, open a new one and run this setup again."
  ok "Salesforce CLI installed"
fi
chmod +x ./SEI_Desktop.command 2>/dev/null
# 3) Sign-in
if sf org display --target-org "$ALIAS" --json >/dev/null 2>&1; then ok "Already signed in"
else
  info "Opening the browser for Salesforce SSO sign-in…"
  sf org login web --alias "$ALIAS" --instance-url "$INSTANCE" || die "Sign-in was not completed. If the \"Salesforce CLI\" app is blocked, ask your Salesforce admin to allow it."
  ok "Signed in"
fi
echo; ok "All set. To load your data, double-click ./SEI_Desktop.command"
read -n 1 -s -r -p "Press any key to close…"; echo
