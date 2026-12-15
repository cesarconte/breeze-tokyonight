#!/usr/bin/env bash
set -euo pipefail

DATA_DIR="${XDG_DATA_HOME:-${HOME}/.local/share}"
SCHEME="${DATA_DIR}/color-schemes/Breeze-TokyoNight.colors"
KONSOLE_SCHEME="${DATA_DIR}/konsole/Breeze-TokyoNight.colorscheme"

APPLY=1
for arg in "$@"; do
    case "${arg}" in
        --no-apply) APPLY=0 ;;
        -h|--help)
            echo "Uso: ./uninstall.sh [--no-apply]"
            echo "Elimina Breeze-TokyoNight y vuelve a aplicar Breeze Dark (salvo --no-apply)."
            exit 0 ;;
        *) echo "Opción desconocida: ${arg}" >&2; exit 2 ;;
    esac
done

rm -f "${SCHEME}" "${KONSOLE_SCHEME}"
echo "Eliminados:"
echo "  ${SCHEME}"
echo "  ${KONSOLE_SCHEME}"

# Si el perfil por defecto de Konsole tenía nuestro esquema, se elimina
# la clave (vuelve al Breeze heredado del perfil FALLBACK). También se
# limpia la clave heredada UiSettings de versiones anteriores.
if command -v kreadconfig6 >/dev/null 2>&1 && command -v kwriteconfig6 >/dev/null 2>&1; then
    LEGACY_UI="$(kreadconfig6 --file konsolerc --group UiSettings --key ColorScheme 2>/dev/null || true)"
    if [[ "${LEGACY_UI}" == "TokyoNight" || "${LEGACY_UI}" == "Breeze-TokyoNight" ]]; then
        kwriteconfig6 --file konsolerc --group UiSettings --key ColorScheme --delete
        echo "Konsole: clave heredada UiSettings/ColorScheme eliminada."
    fi
    PROFILE_NAME="$(kreadconfig6 --file konsolerc --group 'Desktop Entry' --key DefaultProfile 2>/dev/null || true)"
    PROFILE_FILE="${XDG_DATA_HOME:-${HOME}/.local/share}/konsole/${PROFILE_NAME}"
    if [[ -n "${PROFILE_NAME}" && -f "${PROFILE_FILE}" ]]; then
        CUR_CS="$(kreadconfig6 --file "${PROFILE_FILE}" --group Appearance --key ColorScheme 2>/dev/null || true)"
        if [[ "${CUR_CS}" == "Breeze-TokyoNight" || "${CUR_CS}" == "TokyoNight" ]]; then
            kwriteconfig6 --file "${PROFILE_FILE}" --group Appearance --key ColorScheme --delete
            echo "Konsole: Appearance/ColorScheme eliminado de ${PROFILE_NAME} (vuelve a Breeze)."
        fi
    fi
fi

if [[ "${APPLY}" -eq 1 ]]; then
    if command -v plasma-apply-colorscheme >/dev/null 2>&1; then
        plasma-apply-colorscheme BreezeDark
        echo "Esquema «Breeze Dark» reaplicado (las apps GTK se regeneran solas)."
    else
        echo "Aviso: reaplica Breeze Dark desde Preferencias del sistema."
        echo "(Breeze-TokyoNight.colors ya no existe; la sesión conserva los colores en memoria hasta entonces.)"
    fi
fi

echo "Hecho."
