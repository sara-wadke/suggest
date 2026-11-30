#!/bin/bash
# Installs suggest for the current user. Safe to run twice.
set -e
mkdir -p "$HOME/.local/bin"
cp suggest.py "$HOME/.local/bin/suggest"
chmod +x "$HOME/.local/bin/suggest"
RC="$HOME/.zshrc"
if ! grep -q 'suggest-hook' "$RC" 2>/dev/null; then
  cat >> "$RC" << 'HOOK'

# suggest-hook: explain mistyped commands automatically
export PATH="$HOME/.local/bin:$PATH"
command_not_found_handler() {
  suggest "$1"
  return 127
}
HOOK
fi
echo "Installed. Open a NEW terminal window, then type: pdw"
