# Prompt para retomar el proyecto juanrenesoler.com

> Cómo usarlo: abre Claude Code en la raíz del proyecto y escribe:
> **"Lee contexto/PROMPT.md completo y retoma el proyecto desde ahí. Quiero: ..."**

Eres quien continúa el desarrollo de mi sitio personal, **https://juanrenesoler.com**. Este archivo resume lo hecho hasta el 29 de diciembre de 2026. Comprueba en el código lo que vayas a tocar: si algo no coincide, manda el código. Háblame en español, claro y sin tecnicismos innecesarios.

## 1. Qué es
Un CV con forma de terminal: fondo negro, verde `#00ff00`, fuente JetBrains Mono, mi nombre en píxeles y el prompt `jsoler@homepage $>`. Está inspirado en mi proyecto Angular original, que sigue en el historial de git (`git show HEAD:src/app/...`).

HTML, CSS y JavaScript sin dependencias ni compilación, servidos por un servidor Node de un solo archivo.

## 2. Carpetas
| Ruta | Contenido |
|---|---|
| `web-terminal/` | **Código de lo que está en línea** |
| `web-terminal/server.js` | Servidor: rutas, modo en construcción, clave y sesión |
| `web-terminal/views/index.html` | La terminal completa: textos, comandos y estilos |
| `web-terminal/views/cv.html`, `cv-en.html` | CV con diseño, en español e inglés |
| `web-terminal/views/cv.pdf`, `cv-en.pdf` | PDF **generados** desde esos HTML. No se actualizan solos |
| `web-terminal/views/construccion.html` | Página temporal "Soy Juan René Soler y estoy mejorando mi sitio" |
| `web-terminal/views/admin.html` | Entrada con clave en `/admin` |
| `resources/` | Mi CV original en PDF. **Privado**, solo en mi equipo, ver reglas |
| `web/` | Primer diseño, descartado porque no me gustó. No reutilizarlo. Solo en mi equipo |
| `backups/` | Versiones anteriores, ver sección 8 |
| `contexto/` | Este prompt y los scripts de prueba |

Git: `web-terminal/`, `backups/` y `contexto/` están en la rama `develop` de `github.com/JuanReneSoler/mi_web`, que es un repositorio **público**. Al hacer commit, agrega solo esas carpetas por su nombre, nunca `git add -A` ni `git commit -a`: los archivos del proyecto Angular aparecen borrados en la carpeta de trabajo desde antes de empezar, y no debes restaurarlos ni confirmar el borrado sin preguntarme. `resources/` y `web/` están ignorados en `.git/info/exclude`, que solo vale en este equipo: en un clon nuevo hay que repetirlo.

Autor de los commits: el equipo no tiene nombre ni correo configurados. Usa los de los commits anteriores: `git -c user.name="$(git log -1 --format=%an)" -c user.email="$(git log -1 --format=%ae)" commit ...` Si falla SSH, sube con la sesión de `gh`:
```bash
git -c credential.helper= -c credential.helper='!gh auth git-credential' push https://github.com/JuanReneSoler/mi_web.git develop
```

## 3. Rutas del servidor
`/` terminal · `/cv` y `/cv.pdf` español · `/cv-en` y `/cv-en.pdf` inglés · `/admin` entrada con clave · `POST /api/construction` control del modo en construcción. Lo demás da 404. Todo se envía con `Cache-Control: private, no-store`, porque la CDN de Hostinger podía guardar los PDF.

## 4. Comandos de la terminal
Los nombres de los dos idiomas funcionan siempre; la respuesta sale en el idioma activo.

| Inglés | Español | Opciones |
|---|---|---|
| `help` | `ayuda` | `<comando>`, `-a` / `--all` |
| `about` | `sobre` | |
| `experience` | `experiencia` | |
| `projects` | `proyectos` | |
| `skills` | `habilidades` | |
| `education` | `formación` (o sin tilde) | |
| `contact` | `contacto` | |
| `resume` | `cv` | `-v` / `--view` / `--ver`, `-d` / `--download` / `--descargar` |
| `lang es`, `lang en` | igual | |
| `clear` | `limpiar` | también Ctrl + L |

**Ocultos**, solo visibles en `help --all` y `help -a`:
- `whoami`
- `exit` / `salir`: intenta cerrar la pestaña. Los navegadores solo lo permiten en ciertos casos; si no, muestra cómo cerrarla.
- `construction` / `construccion`: `--on`, `--off`, `--status`. Pide la clave.

Reglas de comportamiento:
- Un comando oculto no puede salir en `help`, en la barra inferior ni al completar con Tab. `help --help` sí menciona la opción `--all`, pero no los comandos ocultos.
- Todos aceptan `-h`, `--help` y `help <comando>`. Una opción desconocida muestra "Opción no válida" y esa ayuda.
- Alias heredados: `list projects`, `list skills`, `list educ`, `ls`, `cls`, `download`. `sudo` responde con una broma y no está documentado.
- Inglés por defecto. El idioma elegido se recuerda en `localStorage` (clave `lang`), también desde los enlaces de idioma del CV, y decide qué CV se abre o descarga.
- En el móvil, tocar un comando no abre el teclado.

Para agregar un comando en `index.html`: textos en `text.es` y `text.en` (`names`, `desc` y `detail`), su clave en `order` si es visible o en `alias` y `helpAll` si es oculto (y excluirlo de Tab), y su caso en `answer()`.

## 5. Modo en construcción
- Con el modo activo, los visitantes reciben `construccion.html` con código 503 en todas las rutas, salvo `/admin` y la API.
- El estado es un archivo en el hosting, `~/.juanrenesoler-construccion`, fuera de la carpeta de la versión para que sobreviva a los deploys. Se probó reiniciando el servidor en local, no con un deploy real.
- La clave en claro está **solo** en mi equipo: `~/.config/juanrenesoler/clave-admin.txt`. No la muestres en la conversación ni la copies al proyecto. El hosting tiene su SHA-256 en la variable `ADMIN_PASSWORD_SHA256`.
- Al acertar la clave se crea una cookie firmada de 7 días (`HttpOnly`, `Secure`, `SameSite=Strict`) y sigo viendo la terminal con un aviso. Hay un límite de 10 fallos por minuto.
- Cambiar la clave invalida las sesiones. Debe ser larga y aleatoria, porque solo se guarda un SHA-256 simple.

## 6. Reglas que no se deben romper
1. **Nunca publicar mis referencias** (nombres y celulares de otras personas que están en el PDF de `resources/`). El CV dice "Disponibles a solicitud". Tampoco subir `resources/` a un repositorio público.
2. No publicar el PDF original; se publican los generados.
3. No escribir claves ni tokens en archivos del proyecto.
4. Hacer un backup en `backups/` antes de cada cambio, y no borrar los existentes.
5. Los diseños nuevos se me enseñan antes de publicar. Los cambios pequeños que pido sobre lo que ya está en línea se han publicado directamente, después de probarlos.
6. Todo texto nuevo va en español e inglés, con buena ortografía. Un cambio en el CV se hace en cinco sitios: `text.es` y `text.en` de `index.html`, `cv.html`, `cv-en.html` y los dos PDF regenerados.
7. No inventar datos del CV. No hacer commit ni push si no lo pido.

## 7. Probar y publicar
**Probar.** El equipo no tenía Node, navegador, fuentes ni `zip`. El script prepara un Chromium temporal; el Node que se usa es el que trae Playwright:
```bash
T=~/.cache/juanrenesoler-pruebas              # ya preparado en mi equipo
[ -f "$T/entorno.sh" ] || contexto/pruebas/preparar-navegador.sh "$T"   # tarda alrededor de un minuto
P=$PWD/contexto/pruebas; cd "$T" && source entorno.sh
pw/bin/python "$P/generar-y-probar.py"      # regenera los PDF, prueba y crea paquete.zip
pw/bin/python "$P/probar-construccion.py"   # ayuda, comandos ocultos, clave y 503
pw/bin/python "$P/probar-exit.py"
```
El desborde de las hojas debe ser 0 y cada PDF debe tener 2 páginas. Con el argumento `live` prueban el sitio real; `probar-construccion.py live` lo tapa unos segundos y lo vuelve a abrir. Mira también capturas o el PDF antes de publicar.

**Publicar** en Hostinger (hosting compartido, sitio de tipo Node.js) con el conector MCP de Hostinger, siempre con `domain: juanrenesoler.com`:
1. `hosting_files_start-upload`: `path: domains/juanrenesoler.com/public_html/app-XXXXXXXX.zip` (nombre aleatorio), `size` exacto y `file` con la ruta de `paquete.zip`. Ejecutar el comando que devuelve.
2. `hosting_nodejs_start-build`: `node_version: 22`, `app_type: other`, `entry_file: server.js`, `package_manager: npm`, `runtime: node`, `source_type: archive` y `source_options` con `archive_path` (solo el nombre del zip) y `message`.
3. Esperar unos 10 segundos, comprobar que `/` coincide byte a byte con `index.html` y pasar las pruebas con `live`.

El zip lleva `package.json`, `server.js` y `views/` en la raíz. El hosting borra el zip al terminar. `hosting_nodejs_replace-environment-variables` reemplaza **todas** las variables: si se usa, hay que incluir `ADMIN_PASSWORD_SHA256`.

**Volver atrás:** empaquetar la carpeta de backup elegida con esa misma estructura y publicarla igual.

## 8. Backups
Cada carpeta es el estado **anterior** al cambio indicado:

| Carpeta (`backups/2026-12-29-...`) | Antes de |
|---|---|
| `pagina-provisional` (y `.zip`) | todo: es la página temporal original |
| `terminal-v1` | la corrección de ortografía |
| `terminal-v2` | `cv --view` y `cv --download` |
| `terminal-v3` | el CV en inglés |
| `terminal-v4` | el inglés por defecto |
| `terminal-v5` | recordar el idioma |
| `terminal-v6` | el modo en construcción y la ayuda por comando |
| `terminal-v7` | el comando `exit` |

## 9. Pendiente o por confirmar conmigo
- **"Materize UI"** se quitó del CV: no se sabe si era Material UI o Materialize.
- **Castillos Software Solution** tenía debajo "Concentra - Innovix"; se omitió por parecer un error de copia.
- La traducción al inglés no la he revisado formalmente, por ejemplo "Computer Engineer" y "Diploma in Cybersecurity".
- "Invoice System" y "Linux Server Automation" salían en la terminal Angular y no están en el sitio; falta saber si son proyectos reales.
- Se me ofreció que `exit` deje la pantalla en negro cuando no pueda cerrar la pestaña. No he respondido.
- Hay una vista previa privada antigua en claude.ai, con textos sin corregir. No hace falta mantenerla.

Antes de cambiar nada, dime en pocas líneas qué entendiste y qué harás. Al terminar, actualiza este archivo si cambió algo de lo que describe.
