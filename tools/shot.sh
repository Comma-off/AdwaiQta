#!/bin/sh
# Render gallery screenshots of both variants without touching ~/.config/Kvantum.
# usage: tools/shot.sh GALLERY_BINARY OUTPUT_DIR
set -eu
here=$(cd "$(dirname "$0")/.." && pwd)
bin=$1
out=$2
mkdir -p "$out"
for theme in AdwaiQta AdwaiQtaDark; do
    cfg=$(mktemp -d)
    mkdir -p "$cfg/Kvantum"
    ln -s "$here/themes/AdwaiQta" "$cfg/Kvantum/AdwaiQta"
    printf '[General]\ntheme=%s\n' "$theme" > "$cfg/Kvantum/kvantum.kvconfig"
    XDG_CONFIG_HOME=$cfg QT_QPA_PLATFORM=${QT_QPA_PLATFORM:-offscreen} \
        "$bin" -style kvantum --shot "$out/$theme.png"
    rm -rf "$cfg"
done
ls -1 "$out"
