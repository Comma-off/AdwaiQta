#!/bin/sh
# Install AdwaiQta for the current user.
#   ./install.sh             copy the theme into ~/.config/Kvantum/AdwaiQta
#   ./install.sh --activate  ...and make it the active Kvantum theme
set -eu
src=$(cd "$(dirname "$0")" && pwd)/themes/AdwaiQta
dest=${XDG_CONFIG_HOME:-$HOME/.config}/Kvantum/AdwaiQta

mkdir -p "$dest"
cp "$src"/AdwaiQta.kvconfig "$src"/AdwaiQta.svg \
   "$src"/AdwaiQtaDark.kvconfig "$src"/AdwaiQtaDark.svg "$dest"/
echo "Installed to $dest"

if [ "${1:-}" = "--activate" ]; then
    kvantummanager --set AdwaiQta
    echo "Activated AdwaiQta (use 'kvantummanager --set AdwaiQtaDark' for dark)."
fi
