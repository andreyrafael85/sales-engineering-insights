#!/usr/bin/env bash
# Sales Engineering Insights — Linux setup (no sudo)
# Installs the Salesforce CLI under ~/.local, checks Python and signs you in.
# Usage:  bash install_linux.sh            (sign-in with a browser)
#         bash install_linux.sh --device   (browserless sign-in for servers/SSH)
set -euo pipefail

INSTANCE="$INSTANCE"
ALIAS="${SEI_ALIAS:-minhaorg}"

# URL da org vem do config.json (copie o config.example.json e edite)
CFG="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/config.json"
INSTANCE="$(python3 -c "import json;print(json.load(open('$CFG')).get('instanceUrl',''))" 2>/dev/null)"
case "$INSTANCE" in ""|*SUA-ORG*) echo "Crie o config.json a partir do config.example.json com a URL da sua org."; exit 1;; esac

CLI_DIR="$HOME/.local/share/sf-cli"
BIN_DIR="$HOME/.local/bin"
DEVICE=0
for a in "$@"; do [ "$a" = "--device" ] && DEVICE=1; done

ok()   { printf '\033[32m✓\033[0m %s\n' "$1"; }
info() { printf '• %s\n' "$1"; }
die()  { printf '\033[31m✗ %s\033[0m\n' "$1"; exit 1; }

echo "Sales Engineering Insights · Linux setup"
echo

# 1) Python 3.9+
command -v python3 >/dev/null 2>&1 || die "python3 not found. Install it with your distribution's package manager (e.g. sudo apt install python3 / sudo dnf install python3)."
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' || die "Python 3.9 or newer is required (current: $(python3 --version 2>&1))."
ok "Python $(python3 -c 'import platform; print(platform.python_version())')"

# 2) Salesforce CLI
export PATH="$BIN_DIR:$CLI_DIR/bin:$PATH"
if command -v sf >/dev/null 2>&1; then
  ok "Salesforce CLI already installed: $(sf --version 2>/dev/null | head -1)"
else
  case "$(uname -m)" in
    x86_64|amd64) ARCH="x64" ;;
    aarch64|arm64) ARCH="arm64" ;;
    *) die "Architecture $(uname -m) is not supported by this setup. Install the CLI manually: https://developer.salesforce.com/tools/salesforcecli" ;;
  esac
  URL="https://developer.salesforce.com/media/salesforce-cli/sf/channels/stable/sf-linux-${ARCH}.tar.xz"
  TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
  info "Downloading the Salesforce CLI ($ARCH)…"
  if command -v curl >/dev/null 2>&1; then curl -fsSL "$URL" -o "$TMP/sf.tar.xz" || die "Could not download $URL (no internet or a proxy blocking it?). Download it manually and run again."
  elif command -v wget >/dev/null 2>&1; then wget -q "$URL" -O "$TMP/sf.tar.xz" || die "Could not download $URL (no internet or a proxy blocking it?). Download it manually and run again."
  else die "curl or wget is required to download the CLI."; fi
  command -v xz >/dev/null 2>&1 || die "'xz' is required to unpack it (e.g. sudo apt install xz-utils)."
  rm -rf "$CLI_DIR"; mkdir -p "$CLI_DIR" "$BIN_DIR"
  tar -xJf "$TMP/sf.tar.xz" -C "$CLI_DIR" --strip-components 1
  ln -sf "$CLI_DIR/bin/sf" "$BIN_DIR/sf"
  ok "Salesforce CLI installed in $CLI_DIR"
  for rc in "$HOME/.bashrc" "$HOME/.profile" "$HOME/.zshrc"; do
    [ -f "$rc" ] || continue
    grep -q 'SEI: Salesforce CLI' "$rc" || printf '\n# SEI: Salesforce CLI\nexport PATH="$HOME/.local/bin:$PATH"\n' >> "$rc"
  done
  info "PATH updated (applies to new terminals)."
  sf --version | head -1
fi

# 3) Executable launcher
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
[ -f "$HERE/./SEI_Desktop.sh" ] && chmod +x "$HERE/./SEI_Desktop.sh" && ok "./SEI_Desktop.sh is ready"

# 4) Sign-in
if sf org display --target-org "$ALIAS" --json >/dev/null 2>&1; then
  ok "Already signed in to Salesforce (alias $ALIAS)"
else
  if [ "$DEVICE" = "1" ] || { [ -z "${DISPLAY:-}" ] && [ -z "${WAYLAND_DISPLAY:-}" ]; }; then
    info "Browserless sign-in: open the URL shown on any device, enter the code and sign in with SSO."
    sf org login device --alias "$ALIAS" --instance-url "$INSTANCE"
  else
    info "Opening the browser for Salesforce SSO sign-in…"
    sf org login web --alias "$ALIAS" --instance-url "$INSTANCE"
  fi
  ok "Signed in"
fi

echo
ok "All set. To load your data:  ././SEI_Desktop.sh"
