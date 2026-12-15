#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SCHEME_SRC="${SCRIPT_DIR}/theme/Breeze-TokyoNight.colors"
KONSOLE_SRC="${SCRIPT_DIR}/theme/konsole/Breeze-TokyoNight.colorscheme"
DATA_DIR="${XDG_DATA_HOME:-${HOME}/.local/share}"
SCHEME_DST_DIR="${DATA_DIR}/color-schemes"
KONSOLE_DST_DIR="${DATA_DIR}/konsole"

APPLY=1
KONSOLE=0

usage() {
    cat <<'EOF'
Uso: ./install.sh [--konsole] [--no-apply]

Instala el esquema de colores «Breeze-TokyoNight» (derivado de Breeze Dark)
para_apps Qt/Plasma y GTK, y el esquema de Konsole.

  --konsole    Además fija Breeze-TokyoNight en el perfil por defecto de
               Konsole ([Appearance] ColorScheme, con copia de
               seguridad), igual que hacerlo desde la GUI. Sin esta
               opción el archivo se instala, pero debes elegirlo en
               el perfil de Konsole.
  --no-apply   Solo copia los archivos; no aplica el esquema en la
               sesión actual.

Al aplicar el esquema, Plasma (vía kde-gtk-config) regenera
~/.config/gtk-3.0/colors.css y ~/.config/gtk-4.0/colors.css, que el
módulo colorreload carga en las apps GTK con tema Breeze: no hace
falta un tema GTK propio.
EOF
}

for arg in "$@"; do
    case "${arg}" in
        --konsole) KONSOLE=1 ;;
        --no-apply) APPLY=0 ;;
        -h|--help) usage; exit 0 ;;
        *) echo "Opción desconocida: ${arg}" >&2; usage >&2; exit 2 ;;
    esac
done

for f in "${SCHEME_SRC}" "${KONSOLE_SRC}"; do
    if [[ ! -f "${f}" ]]; then
        echo "Error: no se encuentra ${f}" >&2
        exit 1
    fi
done

mkdir -p "${SCHEME_DST_DIR}" "${KONSOLE_DST_DIR}"
cp -a "${SCHEME_SRC}" "${SCHEME_DST_DIR}/Breeze-TokyoNight.colors"
cp -a "${KONSOLE_SRC}" "${KONSOLE_DST_DIR}/Breeze-TokyoNight.colorscheme"
echo "Instalados:"
echo "  ${SCHEME_DST_DIR}/Breeze-TokyoNight.colors"
echo "  ${KONSOLE_DST_DIR}/Breeze-TokyoNight.colorscheme"

if [[ "${APPLY}" -eq 1 ]]; then
    if command -v plasma-apply-colorscheme >/dev/null 2>&1; then
        plasma-apply-colorscheme Breeze-TokyoNight
        echo "Esquema «Breeze-TokyoNight» aplicado a la sesión."
        echo "Las apps GTK con tema Breeze se actualizan solas vía"
        echo "colors.css de gtk-3.0 (colorreload-gtk-module)."
    else
        echo "Aviso: no se encontró plasma-apply-colorscheme; aplica el esquema"
        echo "desde Preferencias del sistema > Colores y temas > Colores."
    fi
fi

if [[ "${KONSOLE}" -eq 1 ]]; then
    # El esquema manda en el perfil ([Appearance] ColorScheme, heredado
    # del perfil FALLBACK = "Breeze"); UiSettings/ColorScheme de
    # konsolerc es solo un respaldo heredado y no surte efecto si el
    # perfil resuelve el suyo. Se limpia si quedó de una versión anterior.
    if command -v kreadconfig6 >/dev/null 2>&1 && command -v kwriteconfig6 >/dev/null 2>&1; then
        LEGACY_UI="$(kreadconfig6 --file konsolerc --group UiSettings --key ColorScheme 2>/dev/null || true)"
        if [[ "${LEGACY_UI}" == "TokyoNight" || "${LEGACY_UI}" == "Breeze-TokyoNight" ]]; then
            kwriteconfig6 --file konsolerc --group UiSettings --key ColorScheme --delete
            echo "Konsole: eliminada la clave heredada UiSettings/ColorScheme de konsolerc."
        fi
    fi
    PROFILE_NAME=""
    if command -v kreadconfig6 >/dev/null 2>&1; then
        PROFILE_NAME="$(kreadconfig6 --file konsolerc --group 'Desktop Entry' --key DefaultProfile 2>/dev/null || true)"
    fi
    PROFILE_FILE="${KONSOLE_DST_DIR}/${PROFILE_NAME}"
    if [[ -z "${PROFILE_NAME}" || ! -f "${PROFILE_FILE}" ]]; then
        echo "Aviso: no se encontró el perfil por defecto de Konsole (${PROFILE_FILE:-sin DefaultProfile});"
        echo "elige Breeze-TokyoNight en Preferencias del perfil > Apariencia."
    elif ! command -v kwriteconfig6 >/dev/null 2>&1; then
        echo "Aviso: no se encontró kwriteconfig6; elige Breeze-TokyoNight en el perfil de Konsole."
    else
        CURRENT="$(kreadconfig6 --file "${PROFILE_FILE}" --group Appearance --key ColorScheme 2>/dev/null || true)"
        if [[ "${CURRENT}" != "Breeze-TokyoNight" && ! -f "${PROFILE_FILE}.bak-breeze-tokyonight" ]]; then
            cp -a "${PROFILE_FILE}" "${PROFILE_FILE}.bak-breeze-tokyonight"
            echo "Copia de seguridad: ${PROFILE_FILE}.bak-breeze-tokyonight"
        fi
        kwriteconfig6 --file "${PROFILE_FILE}" --group Appearance --key ColorScheme Breeze-TokyoNight
        echo "Konsole: perfil ${PROFILE_NAME} fijado a Breeze-TokyoNight (las pestañas ya abiertas no se actualizan)."
    fi
fi

echo "Hecho. Si Konsole sigue con el esquema anterior, ábrelo y selecciónalo"
echo "en Preferencias del perfil > Apariencia > Esquema de colores."
