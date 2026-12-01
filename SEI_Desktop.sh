#!/usr/bin/env bash
# Sales Engineering Insights - app de desktop (local)
cd "$(dirname "${BASH_SOURCE[0]}")" || exit 1
export PATH="$HOME/.local/bin:$HOME/.local/share/sf-cli/bin:$PATH"
python3 sei_desktop.py "$@"
