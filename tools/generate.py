#!/usr/bin/env python3
"""Genera Breeze-TokyoNight.colors (Plasma) y Breeze-TokyoNight.colorscheme (Konsole).

Parte de /usr/share/color-schemes/BreezeDark.colors (KDE Breeze,
LGPL-2.1-or-later) y sustituye su paleta por la de Tokyo Night tal y
como la distribuye Omarchy 4.6 en themes/tokyo-night/colors.toml:
https://github.com/omacom/omarchy/blob/v4.6.0/themes/tokyo-night/colors.toml

El mapeo es por rol de KColorScheme (seccion/clave), no una sustitucion
ciega de valores: cada contraste de BreezeDark se conserva, solo cambian
los colores. Ver README.md para la tabla completa.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_COLORS = ROOT / "theme" / "Breeze-TokyoNight.colors"
OUT_KONSOLE = ROOT / "theme" / "konsole" / "Breeze-TokyoNight.colorscheme"


def rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def fmt(color) -> str:
    return ",".join(str(c) for c in color)


def mix(a, b, frac_a: float):
    """Mezcla `frac_a` de `a` con el resto de `b`."""
    return tuple(round(b[i] + (a[i] - b[i]) * frac_a) for i in range(3))


# Paleta Tokyo Night segun Omarchy 4.6 (themes/tokyo-night/colors.toml)
P = {
    name: rgb(value)
    for name, value in {
        "accent": "#7aa2f7",
        "selection": "#292e42",
        "muted": "#414868",
        "background": "#1a1b26",
        "dark_background": "#13141c",
        "darker_background": "#0e0e14",
        "lighter_background": "#24283b",
        "foreground": "#a9b1d6",
        "dark_foreground": "#565f89",
        "light_foreground": "#b4bee6",
        "bright_foreground": "#c0caf5",
        "red": "#f7768e",
        "yellow": "#e0af68",
        "orange": "#eb927b",
        "green": "#9ece6a",
        "cyan": "#449dab",
        "blue": "#7aa2f7",
        "magenta": "#ad8ee6",
        "brown": "#75493d",
        "bright_red": "#ff7a93",
        "bright_yellow": "#ff9e64",
        "bright_green": "#b9f27c",
        "bright_cyan": "#0db9d7",
        "bright_blue": "#7da6ff",
        "bright_magenta": "#bb9af7",
    }.items()
}

# Equivalente al BackgroundAlternate que BreezeDark deriva del acento
# (#1e5774 sobre el acento #3daee9): acento oscurecido hacia el fondo.
ACCENT_DARK = mix(P["accent"], P["background"], 0.45)

# (BackgroundNormal, BackgroundAlternate) por seccion, conservando la
# jerarquia de superficies de BreezeDark:
#   ventana < elementos elevados (boton/cabecera/tooltip) y vista < ventana.
SECTION_BG = {
    "Colors:Window": (P["background"], P["lighter_background"]),
    "Colors:View": (P["dark_background"], P["background"]),
    "Colors:Button": (P["lighter_background"], ACCENT_DARK),
    "Colors:Complementary": (P["background"], ACCENT_DARK),
    "Colors:Header": (P["lighter_background"], P["background"]),
    "Colors:Header][Inactive": (P["background"], P["lighter_background"]),
    "Colors:Tooltip": (P["lighter_background"], P["background"]),
    "Colors:Selection": (P["accent"], ACCENT_DARK),
}

# Textos sobre el fondo de seleccion (el acento): en Tokyo Night el texto
# sobre un resaltado azul es oscuro, no blanco.
SELECTION_FG = {
    "ForegroundNormal": P["background"],
    "ForegroundActive": P["background"],
    "ForegroundInactive": mix(P["background"], P["accent"], 0.45),
    "ForegroundLink": P["darker_background"],
    "ForegroundVisited": mix(P["bright_magenta"], P["background"], 0.45),
    "ForegroundNegative": mix(P["red"], P["background"], 0.45),
    "ForegroundNeutral": mix(P["bright_yellow"], P["background"], 0.45),
    "ForegroundPositive": mix(P["green"], P["background"], 0.45),
}

COMMON_FG = {
    "ForegroundNormal": P["bright_foreground"],
    "ForegroundInactive": P["foreground"],
    "ForegroundActive": P["accent"],
    "ForegroundLink": P["bright_blue"],
    "ForegroundVisited": P["bright_magenta"],
    "ForegroundNegative": P["red"],
    "ForegroundNeutral": P["bright_yellow"],
    "ForegroundPositive": P["green"],
}

WM = {
    "activeBackground": P["lighter_background"],
    "inactiveBackground": P["background"],
    "activeForeground": P["bright_foreground"],
    "inactiveForeground": P["foreground"],
    "activeBlend": P["bright_foreground"],
    "inactiveBlend": P["foreground"],
}


def replacement(section: str, key: str):
    if section in SECTION_BG:
        if key == "BackgroundNormal":
            return SECTION_BG[section][0]
        if key == "BackgroundAlternate":
            return SECTION_BG[section][1]
    if section == "Colors:Selection" and key in SELECTION_FG:
        return SELECTION_FG[key]
    if section.startswith("Colors:") and key in COMMON_FG:
        return COMMON_FG[key]
    if section.startswith("Colors:") and key in ("DecorationFocus", "DecorationHover"):
        return P["accent"]
    if section == "WM" and key in WM:
        return WM[key]
    if section == "ColorEffects:Disabled" and key == "Color":
        return P["dark_foreground"]
    return None


def generate_colorscheme(src: Path) -> str:
    out = []
    section = ""
    in_general = False
    seen_scheme_name = False

    for raw in src.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1]
            in_general = section == "General"
            out.append(raw)
            if in_general:
                out.append("ColorScheme=Breeze-TokyoNight")
                out.append("Name=Breeze-TokyoNight")
                out.append("Name[es]=Breeze-TokyoNight")
                seen_scheme_name = True
            continue
        if not line or line.startswith("#"):
            out.append(raw)
            continue
        if "=" not in line:
            out.append(raw)
            continue
        key, _value = line.split("=", 1)
        if in_general:
            # ColorScheme/Name ya escritos arriba; se descartan todas las
            # traducciones Name[xx] de BreezeDark para no mentir.
            if key == "ColorScheme" or key.startswith("Name"):
                continue
            out.append(raw)  # p. ej. shadeSortColumn=true
            continue
        new = replacement(section, key.strip())
        if new is not None:
            out.append(f"{key.strip()}={fmt(new)}")
        else:
            out.append(raw)

    if not seen_scheme_name:
        raise SystemExit("Error: BreezeDark.colors no contiene seccion [General]")
    header = (
        "# Derivado de BreezeDark.colors (KDE Breeze, LGPL-2.1-or-later)\n"
        "# con la paleta de Tokyo Night de Omarchy 4.6. Regenerar con\n"
        "# tools/generate.py. Los efectos [ColorEffects:*] se conservan de\n"
        "# BreezeDark salvo el tinte de texto deshabilitado.\n"
    )
    return header + "\n".join(out) + "\n"


def generate_konsole() -> str:
    # Mapeo ANSI identico al de las plantillas de terminal de Omarchy
    # (default/themed/kitty.conf.tpl y foot.ini.tpl en v4.6.0):
    # color0..7 = background, red, green, yellow, blue, magenta, cyan,
    # foreground; color8..15 = muted, bright_* y bright_foreground.
    ansi = [
        (P["background"], P["muted"]),
        (P["red"], P["bright_red"]),
        (P["green"], P["bright_green"]),
        (P["yellow"], P["bright_yellow"]),
        (P["blue"], P["bright_blue"]),
        (P["magenta"], P["bright_magenta"]),
        (P["cyan"], P["bright_cyan"]),
        (P["foreground"], P["bright_foreground"]),
    ]
    lines = [
        "# Derivado de la paleta Tokyo Night de Omarchy 4.6 con el mismo",
        "# mapeo ANSI que sus plantillas de terminal. Regenerar con",
        "# tools/generate.py.",
        "[Background]",
        f"Color={fmt(P['background'])}",
        "",
        "[BackgroundIntense]",
        f"Color={fmt(P['lighter_background'])}",
        "",
        "[BackgroundFaint]",
        f"Color={fmt(P['dark_background'])}",
        "",
    ]
    for i, (normal, intense) in enumerate(ansi):
        faint = P["dark_background"] if i == 0 else mix(normal, P["background"], 0.60)
        for suffix, color in (("", normal), ("Intense", intense), ("Faint", faint)):
            lines += [f"[Color{i}{suffix}]", f"Color={fmt(color)}", ""]
    lines += [
        "[Foreground]",
        f"Color={fmt(P['foreground'])}",
        "",
        "[ForegroundIntense]",
        f"Color={fmt(P['bright_foreground'])}",
        "",
        "[ForegroundFaint]",
        f"Color={fmt(P['dark_foreground'])}",
        "",
        "[General]",
        "Description=Breeze-TokyoNight",
        "Opacity=1",
        "Wallpaper=",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/usr/share/color-schemes/BreezeDark.colors")
    if not src.is_file():
        print(f"Error: no se encuentra {src}", file=sys.stderr)
        return 1
    OUT_COLORS.write_text(generate_colorscheme(src), encoding="utf-8")
    OUT_KONSOLE.write_text(generate_konsole(), encoding="utf-8")
    print(f"Generados:\n  {OUT_COLORS}\n  {OUT_KONSOLE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
