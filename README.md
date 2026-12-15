# Breeze TokyoNight (KDE Plasma 6)

Esquema de colores para KDE Plasma 6 derivado de **Breeze Dark** sustituyendo su paleta por la de **Tokyo Night** tal y como la distribuye Omarchy 4.6 (`themes/tokyo-night/colors.toml`). Pensado para conseguir en CachyOS/KDE el mismo aspecto cromático que el tema Tokyo Night de Omarchy, manteniendo intacta la estructura visual de Breeze (widgets, Plasma, decoraciones).

El repositorio se llama `breeze-tokyonight`, el esquema se instala como `Breeze-TokyoNight.colors` y aparece en Preferencias del sistema como **«Breeze-TokyoNight»**.

## Qué incluye —y qué no hace falta—

Un esquema `.colors` de KDE es suficiente para casi todo, porque en Plasma los colores son *roles* que consumen el estilo de widgets, el tema de escritorio y las decoraciones:

| Pieza | ¿Cubierta? | Cómo |
| --- | --- | --- |
| Widgets Qt (estilo Breeze) | Sí | El estilo Breeze lee la paleta derivada de `KColorScheme` (secciones `Colors:*`). |
| Plasma (panel, applets, notificaciones, lanzador) | Sí | El tema de escritorio Breeze colorea sus SVG con los roles del esquema; no hace falta un tema de escritorio propio. |
| Decoraciones de ventana (KWin/Breeze) | Sí | Sección `[WM]` del esquema. |
| **GTK 3/4** | Sí, sin tema GTK propio | Ver «GTK» más abajo: lo tiñe el propio mecanismo de kde-gtk-config. |
| Konsole | Sí, archivo aparte | `Breeze-TokyoNight.colorscheme` (el esquema de Plasma no cambia la terminal). |
| Fuentes, iconos, fondo de pantalla, splash/login | No | Son piezas independientes en Preferencias; este tema no las toca (se mantienen Breeze). |

### GTK: por qué basta el esquema

Las apps GTK en Plasma usan el tema GTK **Breeze del sistema** (concretamente tu ajuste `gtk-theme-name`). Al cambiar el esquema de colores, el módulo `kde-gtk-config` (kded) regenera `~/.config/gtk-3.0/colors.css` y `~/.config/gtk-4.0/colors.css` con los `@define-color *_breeze` calculados desde los roles del esquema vigente, y el módulo `colorreload-gtk-module` los carga en las apps GTK en caliente. Es el mismo mecanismo con el que Breeze Dark tiñe GTK hoy: no hay un CSS GTK «oscuro» que mantener, los colores salen del esquema.

Condiciones y límites:

- Hay que mantener como estilo de aplicación GTK el **Breeze** del sistema (Preferencias > Colores y temas > Estilo de aplicación GTK). Si eliges otro tema GTK, mandará ese.
- Las apps **libadwaita** ignoran el tema GTK (pasa también con Breeze Dark); no hay esquema KDE que las tiña.
- Fuera de una sesión KDE, sin el módulo colorreload, las apps GTK usan los colores estáticos del tema Breeze instalado.

## Mapeo de la paleta

El archivo se genera desde `/usr/share/color-schemes/BreezeDark.colors` conservando su estructura, orden y efectos (`[ColorEffects:*]`, salvo el tinte del texto deshabilitado), y sustituyendo cada rol:

**Textos y decoración** (en `Button`, `Complementary`, `Header`, `Tooltip`, `View`, `Window`):

| Rol en BreezeDark | Valor Breeze | Tokyo Night (Omarchy 4.6) |
| --- | --- | --- |
| `ForegroundNormal` | `#fcfcfc` | `bright_foreground` `#c0caf5` |
| `ForegroundInactive` | `#a1a9b1` | `foreground` `#a9b1d6` |
| `ForegroundActive`, `DecorationFocus/Hover` | `#3daee9` | `accent` `#7aa2f7` |
| `ForegroundLink` | `#1d99f3` | `bright_blue` `#7da6ff` |
| `ForegroundVisited` | `#9b59b6` | `bright_magenta` `#bb9af7` |
| `ForegroundNegative` | `#da4453` | `red` `#f7768e` |
| `ForegroundNeutral` | `#f67400` | `bright_yellow` `#ff9e64` |
| `ForegroundPositive` | `#27ae60` | `green` `#9ece6a` |

**Fondos** (se conserva la jerarquía de superficies de BreezeDark):

| Sección | `BackgroundNormal` | `BackgroundAlternate` |
| --- | --- | --- |
| `Window` | `background` `#1a1b26` | `lighter_background` `#24283b` |
| `View` | `dark_background` `#13141c` | `background` `#1a1b26` |
| `Button`, `Header`, `Tooltip` | `lighter_background` `#24283b` | `background` `#1a1b26` |
| `Header` inactivo, `Complementary` | `background` `#1a1b26` | `lighter_background` / acento oscurecido |
| `Selection` | `accent` `#7aa2f7` | acento oscurecido `#455884` |

Notas de diseño:

- El `selection` de Omarchy (`#292e42`) es el color de *selección de texto en terminal*, no el fondo de elemento seleccionado de KDE; por eso `Colors:Selection/BackgroundNormal` usa el `accent`, igual que BreezeDark usa `#3daee9`.
- Sobre ese fondo el texto pasa a oscuro (`background` `#1a1b26`, contraste ≈ 6,8:1), como en el propio Tokyo Night; los tonos semánticos sobre selección se oscurecen mezclándolos con `background` al 45 % (igual que BreezeDark oscurece los suyos).
- `[WM]` (título de ventana): activa sobre `#24283b` con texto `#c0caf5`; inactiva sobre `#1a1b26` con texto `#a9b1d6`.
- Contraste de los roles principales sobre sus fondos: texto normal ≈ 9–11:1, inactivo ≈ 8:1, activo ≈ 5,8:1.

El esquema de Konsole usa el mapeo ANSI de las plantillas de terminal de Omarchy (`color0..7` = `background, red, green, yellow, blue, magenta, cyan, foreground`; `color8..15` = `muted, bright_*`, `bright_foreground`), con los `*Faint` oscurecidos hacia `background`.

## Estructura

```text
breeze-tokyonight/
├── LICENSE
├── README.md
├── install.sh
├── uninstall.sh
├── tools/
│   └── generate.py          # regenera los temas desde BreezeDark + paleta Omarchy
└── theme/
    ├── Breeze-TokyoNight.colors                # esquema Plasma/KDE
    └── konsole/Breeze-TokyoNight.colorscheme   # esquema Konsole
```

## Instalación

```bash
./install.sh            # instala y aplica el esquema en la sesión actual
./install.sh --konsole  # además lo fija como esquema global de Konsole
./install.sh --no-apply # solo copia los archivos
```

Copia:

- `Breeze-TokyoNight.colors` → `~/.local/share/color-schemes/`
- `Breeze-TokyoNight.colorscheme` → `~/.local/share/konsole/`

y aplica el esquema con `plasma-apply-colorscheme Breeze-TokyoNight`, lo que además regenera los `colors.css` de GTK. Para Konsole hay que elegir «Breeze-TokyoNight» en el perfil (Apariencia > Esquema de colores), o usar `--konsole` para escribir `ColorScheme=Breeze-TokyoNight` en el perfil por defecto (`[Appearance]`, igual que hace la GUI; con copia `<perfil>.bak-breeze-tokyonight` —ojo: `UiSettings/ColorScheme` en `konsolerc` no manda sobre el perfil). Las pestañas de Konsole ya abiertas no se actualizan hasta abrir una nueva.

> Si ya tenías un `Breeze-TokyoNight.colors` de otro paquete (p. ej. de KDE Store), la instalación lo sobrescribe en tu carpeta local y la desinstalación lo elimina.

## Desinstalación

```bash
./uninstall.sh           # elimina los archivos y reaplica Breeze Dark
./uninstall.sh --no-apply
```

## Verificación rápida

```bash
plasma-apply-colorscheme --list-schemes | grep -i tokyo
grep theme_selected_bg_color_breeze ~/.config/gtk-3.0/colors.css   # debe salir #7aa2f7
kreadconfig6 --file kdeglobals --group General --key ColorScheme # Breeze-TokyoNight
```

## Regenerar desde un BreezeDark distinto

```bash
python3 tools/generate.py [/ruta/a/BreezeDark.colors]
# por defecto: /usr/share/color-schemes/BreezeDark.colors
```

Útil cuando una actualización de Plasma cambie los roles de BreezeDark: el generador conserva todo lo que no mapea explícitamente.

## Licencia y atribuciones

LGPL-2.1-or-later (ver [LICENSE](LICENSE)), como Breeze.

- Derivado de `BreezeDark.colors` del proyecto KDE Breeze (autores en el encabezado del archivo generado).
- Paleta Tokyo Night tomada de Omarchy 4.6: <https://github.com/omacom/omarchy/blob/v4.6.0/themes/tokyo-night/colors.toml>
