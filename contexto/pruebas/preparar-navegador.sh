#!/usr/bin/env bash
# Prepara un Chromium temporal con Playwright, sin instalar nada en el sistema (Arch Linux).
# Uso: preparar-navegador.sh CARPETA_DE_TRABAJO
set -euo pipefail
T=$(mkdir -p "$1" && cd "$1" && pwd); cd "$T"
mkdir -p pk libs fonts
(python3 -m venv pw && pw/bin/pip -q install playwright && PLAYWRIGHT_BROWSERS_PATH=$T/br pw/bin/playwright install chromium >/dev/null) &
nav=$!
pacman -Spdd nspr nss at-spi2-core libx11 libxcomposite libxdamage libxext libxfixes libxrandr mesa libxcb \
  libxkbcommon alsa-lib libxau libxdmcp libxrender libxi libdrm wayland ttf-dejavu | grep '^http' |
  xargs -P8 -I{} sh -c 'curl -fsSL --max-time 90 -o "pk/$(basename "{}")" "{}"'
for f in pk/*; do bsdtar -xf "$f" -C libs usr/lib usr/share/fonts 2>/dev/null || true; done
find libs -name '*.ttf' -exec cp {} fonts/ \;
echo "<?xml version=\"1.0\"?><!DOCTYPE fontconfig SYSTEM \"fonts.dtd\"><fontconfig><dir>$T/fonts</dir><cachedir>$T/fc</cachedir></fontconfig>" > fonts.conf
wait $nav
cat > entorno.sh <<X
export LD_LIBRARY_PATH=$T/libs/usr/lib FONTCONFIG_FILE=$T/fonts.conf PLAYWRIGHT_BROWSERS_PATH=$T/br
X
echo "Listo. Desde $T: source entorno.sh && pw/bin/python RUTA_DEL_SCRIPT [live]"
