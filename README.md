# AdwaiQta

The GNOME **libadwaita** look (GNOME 47+, default blue accent) for Qt 5 and Qt 6
applications, as a [Kvantum](https://github.com/tsujan/Kvantum) theme. It comes
in a light variant (`AdwaiQta`) and a dark one (`AdwaiQtaDark`).

## What it reproduces

| libadwaita | AdwaiQta |
|---|---|
| Buttons/entries: `alpha(currentColor, .10)` fills, 6px radius, hover .15, active/checked .30 | same alphas, drawn translucent so they sit on any background |
| Flat buttons: hover .07, active .16, checked .10 | toolbar buttons and auto-raise tool buttons |
| Focus ring: 2px `alpha(accent_color, .5)` | buttons, combos, tabs, line edits |
| 20px checks (radius 6) and radios: accent fill with white mark | same; plain check marks and bullets in menus, like popover menus |
| Overlay scrollbars: 8px pill, opacity .2/.4/.6, thin when idle | transient scrollbars |
| Scale: 4px trough, white 20px knob | QSlider |
| Popover menus: 10px radius, 1px border, soft shadow | QMenu (rounded and shadowed when a compositor is running) |
| Header bar: `headerbar_bg` with a 1px shade line, backdrop color when the window is inactive | merged menubar + toolbar |
| AdwTabBar pill tabs | QTabBar |
| Rows: rounded selection `alpha(accent_bg, .25)`, subtle hover | item views |
| Boxed-list cards (12px radius) | QGroupBox, with the title above the card |

The palette uses libadwaita's 1.6 named colors: `window_bg`, `view_bg`,
`headerbar_bg`, `popover_bg`, `card_bg`, `accent_bg` and `accent_color`.

## Install

```sh
./install.sh --activate        # copies to ~/.config/Kvantum/AdwaiQta and selects it
```

You can also install the folder `themes/AdwaiQta` with *Kvantum Manager → Install/Update Theme*.
The dark variant lives in the same folder: select `AdwaiQtaDark`. Apps
started with `-style kvantum-dark` also pick the dark variant on their own.

Qt applications must also use the Kvantum style:

* **GNOME or other non-KDE desktops:** `export QT_STYLE_OVERRIDE=kvantum`
  (for example in `~/.config/environment.d/qt.conf`), or select *kvantum* in qt6ct/qt5ct.
* **Plasma:** System Settings → Colors & Themes → Application Style → *kvantum*.

## Building / changing it

You don't draw the theme in Inkscape. `generate.py` describes every
widget as stacked layers (fills, rings and shadows on rounded rectangles) and
cuts them into Kvantum's nine-piece SVG objects. To change a color, radius or alpha:

```sh
python3 generate.py            # rewrites themes/AdwaiQta/*.svg and *.kvconfig
```

The script has no dependencies besides Python 3. The palettes sit at the top of the
file. To use another accent color, change `accent_bg`, `accent_bg_hover` and `accent`.

### Preview

```sh
cmake -S tools/gallery -B build && cmake --build build
tools/shot.sh build/adwaiqta-gallery shots/      # offscreen PNGs of both variants
```

`shot.sh` points `XDG_CONFIG_HOME` at a temporary folder, so it never touches
your real Kvantum settings. Each variant gets three PNGs: the widget gallery, a
popup menu, and a sheet of hover, pressed, checked and focus states.
`kvantumpreview` works too once the theme is installed.

## Known limitations (Kvantum/Qt, not fixable from a theme)

* Offscreen renders and sessions without a compositor show menus and tooltips
  with square corners and no shadow, which is Kvantum's fallback.
* On Wayland, if an app switches to Kvantum while running (for example, Prism
  Launcher's theme setting), popups that already exist can't become
  transparent, so their shadow margins show black. Restart the app to fix it.
* Inline spin box `−`/`+` buttons don't show a hover background.
* Default (dialog) buttons aren't drawn as blue "suggested-action" buttons,
  because Kvantum can't give them a separate text color.
* QML / Qt Quick apps don't use QStyle and won't pick up the theme.

## License

BSD-2-Clause, see [LICENSE](LICENSE).
