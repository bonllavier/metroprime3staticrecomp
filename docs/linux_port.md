# Port de Linux (recompilación estática RM3E01_00)

Rama `main` (el port de Linux empezó en `linux-port`, que se conserva para experimentos). Objetivo: el mismo ejecutable que en Windows, compilado de forma nativa para Linux x86_64 con Aurora (Dawn/Vulkan + SDL3), leyendo la imagen de disco del jugador en tiempo de ejecución.

## Estado actual (2026-11-11, `linux-port` 3234e72b)

- El juego arranca y se juega en Linux a 60 FPS estables (Ubuntu 22.04, X11, RTX 3050 con driver 580, i7-4790), con audio y lectura del RVZ en tiempo de ejecución. Se comprobó una partida nueva desde el arranque.
- Precarga de shaders: ~15 s con la caché caliente, ~4-5 min sin caché, con un máximo de ~2,3 GB de memoria.
- Funciona: pantallas propias de la correa, configuración por defecto de la versión publicada (iconos de teclado, vista con ratón, efectos), icono de la ventana, guardado de la caché Vulkan.
- Implementado sin QA del usuario: iconos de mando Xbox/PlayStation (se generan al usar un mando por primera vez), logros, F1/F9/F12, Wayland, Wiimote por Bluetooth (no investigado).
- Desde el 11 de noviembre de 2026, Windows y Linux se desarrollan en una sola rama, `main`, y las dos copias de trabajo (NTFS y `/mnt/mp3port/src/recomp`) usan esa rama. `parallel-experiment` y `linux-port` se conservan para experimentos y pueden quedarse atrás. Los cambios de Linux van bajo `#if defined(__linux__)`, y las correcciones comunes se describen aquí. Para pasar trabajo de una copia a la otra: commit, push a `main` y `git pull --ff-only` en la otra.

## Entorno de desarrollo verificado

Ubuntu 22.04, NVIDIA RTX 3050 (driver 580), todo dentro de un disco dedicado montado en `/mnt/mp3port`:

| Componente | Versión | Origen |
|---|---|---|
| clang / lld / llvm-ar | 22.1.8 | `Launcher/prepare-portable-tools.sh` (hash fijado) |
| CMake / Ninja | 4.3.3 / 1.13.2 | el mismo script |
| .NET SDK | 8.0.428 | `dotnet-install.sh --channel 8.0` |
| Rust | 1.99.1 | `rustup` (la misma versión que exige `build_nod_ffi`) |
| Dawn | v20260603.191052 | paquete precompilado que fija Aurora |
| SDL3 | 3.4.4 | Aurora (vendor) |

`source /mnt/mp3port/env.sh` coloca herramientas, cachés de NuGet/Cargo/pip y temporales en ese disco.

Paquetes del sistema (cabeceras; ~37 MB):

```bash
sudo apt-get install libfuse2 build-essential pkg-config libasound2-dev libx11-dev libxext-dev \
  libxrandr-dev libxcursor-dev libxfixes-dev libxi-dev libxss-dev libxtst-dev libxkbcommon-dev \
  libdrm-dev libgbm-dev libgl1-mesa-dev libgles2-mesa-dev libegl1-mesa-dev libdbus-1-dev libudev-dev \
  libusb-1.0-0-dev libpipewire-0.3-dev libwayland-dev libdecor-0-dev liburing-dev libstdc++-12-dev
```

- `libstdc++-12-dev` es obligatorio en Ubuntu 22.04: clang 22 elige las cabeceras de GCC 12 y sin ese paquete no encuentra `<vector>`.
- No instalar `libjack-dev` en sistemas con Ubuntu Studio: sustituye jackd2 y desinstala su entorno de audio. SDL funciona sin JACK (PipeWire/ALSA).
- `libpulse-dev` es opcional; el audio sale por PipeWire o ALSA.

## Construcción

```bash
source /mnt/mp3port/env.sh && cd $MP3PORT/src
recomp/tools/build_nod_ffi.sh                                   # nod 6a54b418, x86_64-unknown-linux-gnu
clang++ -std=c++20 -O2 -fuse-ld=lld -I$MP3PORT/tools/nod-source/nod-ffi/include \
  recomp/tools/nod_extract_build_inputs.cpp \
  $MP3PORT/tools/nod-source/target/x86_64-unknown-linux-gnu/release/libnod.a -lpthread -ldl -lm \
  -o $MP3PORT/builds/tools/nod_extract_build_inputs
$MP3PORT/builds/tools/nod_extract_build_inputs "<imagen.rvz|iso>" $MP3PORT/builds/disc-extraction-rm3e01 "RSO/Rev2 Production/"
recomp/tools/build_prime_runtime.sh -j 8
```

`nod_extract_build_inputs` extrae del disco, con validación de hashes de la partición, solo las entradas privadas del build (DOL, FST, 74 RSO y `selfile.sel`). Se enlazan en `recomp/.tools/disc-extraction-rm3e01` y `decomp/orig/RM3E01_00`, las mismas rutas que usa Windows. No son un requisito del juego, que sigue leyendo la imagen.

`build_prime_runtime.sh` es el equivalente de `build_prime_runtime.ps1`, con los mismos pasos y comprobaciones: traductores .NET, los 74 RSO (conversión, traducción, verificación independiente de relocaciones y registro), las reparaciones de switch del DOL, los hooks, la semilla de pipelines, los shards y el build con CMake/Ninja. No incluye `repair_prime_clock_metadata.py`, que corrige un problema del reloj de Windows.

Dependencias externas al repo `recomp` que el pipeline lee por ruta relativa (copiar desde el árbol de Windows):

- `tools/inspect_startup_rso.py`, `tools/inspect_static_sel.py`
- `decomp/config/RM3E01_00/symbols.txt`, `recovered_leaf.json`

### Base de traducción

`generated/RM3E01_00_conservative` se usa tal como la produjo Windows el 20 de octubre de 2026, que es la base validada en juego. El traductor actual genera 101 funciones distintas (guarda más registros); esa salida está aparte, en `builds/translation_linux_current`, para revisarla. El script de Windows tampoco regenera la base.

**Corrección (28/12/2026, issue #1):** no todas las diferencias son registros guardados. `fn_804B9340` pierde los 8 casos de su switch con el traductor actual (el `slwi` va antes del `cmplwi` y `JumpTableDetector` no encuentra el límite): una compilación desde cero se cerraba al empezar partida. A la base del 20/10 le faltan, al revés, 12 destinos de `fn_80454F2C`. Las dos tablas están en `config/RM3E01_00/dol_jump_tables.json`, y los scripts de build ejecutan `audit_prime_dol_switches.py --strict`.

Una base traducida en Linux tampoco pasaba `prepare_prime_runtime_hooks.py`: 7 hashes fijados son de archivos con CRLF (la base de Windows) y el traductor escribe LF en Linux. Ahora se comparan sin depender del final de línea. No se había visto porque Linux reutilizaba la base de Windows.

**Validación en Windows (29/12/2026, issue #1):** compilación desde cero en una carpeta nueva (traducción de `main.dol` y nod incluidos; herramientas enlazadas a las ya instaladas), 14.137 pasos en 105 min con 6 trabajos. La grabación de QA `desde_inicio1` (partida nueva, 26.409 fotogramas) termina sin errores con esa compilación y con la de trabajo. Control negativo: sin los 8 casos de `fn_804B9340`, la misma grabación se cierra con `missing_jump_target 0x804B94F0`, como en el issue. Fallo añadido que se corrigió: `build_prime_runtime.ps1` se detenía en carpetas configuradas por versiones anteriores, porque la caché de CMake guardaba la ruta de `windres` con barras invertidas. Sin probar en Windows: la descarga de las herramientas en una PC sin ellas y los ejecutables de Trilogy.

### Verificaciones

- Pruebas de plataforma (`MKW_PLATFORM_TESTS_ONLY`): 30/30 PASS.
- Compilación del runtime con perfil Prime sin shards: `-DMKW_LINUX_RUNTIME_COMPILE_CHECK=ON`, objetivo `mkw_linux_runtime_check`.
- `nod` en Linux: el `main.dol` leído del RVZ tiene el SHA-1 fijado `3e81f9b0…224b2`; los 75 archivos extraídos son idénticos a la extracción de Windows.
- La toolchain portable no incluye `ctest`: ejecutar los binarios de prueba directamente.

## Equivalencias Windows → Linux

| Función | Windows | Linux | Estado |
|---|---|---|---|
| Vista con ratón | `SetCursorPos`/`ClipCursor`/`GetCursorPos` en cada lectura KPAD | modo relativo de SDL3 (XInput2 en X11; relative-pointer + pointer-constraints en Wayland); `xrel/yrel` → `AddMotion` | implementado, pendiente de QA en juego |
| Salir/reiniciar (`OSRestart`) | `CreateProcessW` + `WaitForSingleObject` | `posix_spawn` + `pidfd_open`/`poll` (sondeo con `kill` en kernels antiguos) | implementado |
| Menú Trilogy | `Corruption_3 Trilogy Menu.exe` | `Corruption_3 Trilogy Menu` | implementado |
| Medición del refresco (seguir al monitor, sincronizar imágenes, "Seen / uneven") | DXGI `WaitForVBlank` | X11 Present con UST (Mesa, XWayland, Steam Deck) o `GLX_SGI_video_sync` (NVIDIA, un monitor); nada en Wayland nativo | implementado; probado con NVIDIA; ver "Medición del refresco en Linux" |
| Selector de imagen de disco | `IFileOpenDialog` / `MessageBoxW` | `SDL_ShowFileDialogWithProperties` (portal XDG / zenity) / `SDL_ShowMessageBox` | implementado |
| Informe F12 | DXGI, `RtlGetVersion`, GDI+, `explorer.exe` | `/sys/class/drm`, `/etc/os-release`, `/proc/meminfo`, `__get_cpuid`, `SDL_SavePNG`, `SDL_OpenURL` (la carpeta se abre con una URL `file://` codificada: con espacios o acentos en la ruta no abría nada) | implementado; el 15/11 se añadieron al `system.txt` el estado del renderizador y de la caché de shaders (código común). Pendiente de QA del usuario en Linux. Si el escritorio captura F12 (Yakuake en KDE), usar F1 > Diagnostics > *Create bug report* |
| Capturas | JPEG por GDI+ | PNG por `SDL_SavePNG` | implementado |
| Fuente del HUD (aviso de vista con ratón y avisos de logros, 34 px) | Bahnschrift / Segoe UI / Arial negrita de `%WINDIR%\Fonts` | la sans negrita del sistema que usan los iconos (`PrimeIconCanvas::FontPath`: Noto, DejaVu o Liberation) | implementado 16/11/2026 (antes, en Linux, la fuente pequeña de ImGui) |
| Idioma del aviso de vista con ratón | `GetUserDefaultUILanguage` (español o inglés) | `SDL_GetPreferredLocales` (primer idioma del escritorio) | implementado 16/11/2026 (antes, en Linux, siempre inglés) |
| Nombre de tecla según distribución | `GetKeyNameTextW` | `SDL_GetKeyFromScancode` + `SDL_GetKeyName` | implementado |
| Búsqueda de actualizaciones | WinHTTP | `HostHttps` (libcurl por `dlopen`, solo HTTPS, también en redirecciones) | implementado |
| Borrado seguro de contraseña | `SecureZeroMemory` | `explicit_bzero` | implementado |
| ReShade | DLL para D3D12 | — | fuera del port de Linux por ahora (decisión del usuario) |
| Iconos de teclado y de mando en pantalla (Xbox, PlayStation, Nintendo, GameCube) | GDI+ | `PrimeIconCanvas`: formas por distancia con antialiasing + `stb_truetype` (ImGui) con una sans negrita del sistema (Noto Sans, DejaVu Sans, Liberation Sans); misma geometría, colores e inversión de filas. La lógica de qué icono va con cada acción es común a las dos plataformas (`IconBackend`) | implementado, pendiente de QA en juego |
| Entrada y tipo de mando | SDL3 | SDL3 (HIDAPI/hidraw, evdev, udev) | ya era común |
| Logros (RetroAchievements) | WinHTTP + DPAPI + GDI+ | `HostHttps` + Secret Service por `libsecret` (`dlopen`; sin servicio de secretos la sesión no se recuerda y nunca se guarda en claro) + `SDL_LoadPNG_IO`; rcheevos v12.5.0 fijado en `.tools/rcheevos` | implementado, pendiente de QA |
| Overlay de rendimiento F9 | `GetProcessTimes`, Toolhelp32, PDH `GPU Engine` | `CLOCK_PROCESS_CPUTIME_ID`, `/proc/self/task/*/stat`, DRM fdinfo `drm-engine-*` (amdgpu, i915/xe, nouveau; el driver propietario de NVIDIA puede no publicarlo) | implementado |
| Núcleo reservado para el juego | `GetLogicalProcessorInformationEx`, `SetThreadAffinityMask`, `SetThreadIdealProcessor` (sugerencia, no se hereda) | `/sys/.../thread_siblings_list`, `pthread_setaffinity_np`. Los trabajadores pesados (hilo GX, decodificador, compilación de shaders, texturas) quedan fuera del núcleo del juego. Se usa la máscara del proceso capturada al arrancar, y el hilo del juego no se fija. i7-4790: CPU 3+7 libres para el juego; 0-2 y 4-6 para los trabajadores | corregido 2026-11-11: antes el hilo del juego se fijaba a 3+7, sus hilos hijos heredaban esa máscara y `keep_off_game_core` calculaba una máscara vacía. El hilo GX, el decodificador y la compilación corrían todos en ese núcleo. Repetición `hangar_1x_window`: de 44,6 FPS (70/105 ventanas < 57) a 59,4 (1/80, la del arranque) |
| Prioridad y nombre de hilos | `SetThreadPriority` (juego, GX, decodificador y fotograma por encima de lo normal; compilación y texturas por debajo), `SetThreadDescription` | el usuario no puede bajar su nice (`RLIMIT_NICE` 0), así que la subida va por `SDL_SetCurrentThreadPriority(HIGH)`, que pide nice -10 a RealtimeKit por D-Bus (`host_cores::raise_thread_priority`). El hilo del juego lo repite tras `aurora_initialize`, cuando SDL ya tiene D-Bus. Fondo: nice 5 / 10. `pthread_setname_np` | implementado 2026-11-11: juego, GX, decodificador, fotograma y presentador a -10 comprobados con `ps -L`. `hangar_1x_window`: 59,4 → 59,84 FPS (2/80 ventanas a 55) |
| Espera activa al final del retrace VI | `YieldProcessor` | `pause` (x86) / `yield` (ARM) | implementado |
| Validación SHA-256 de los RSO | BCrypt | mbedTLS (`mbedtls_sha256`) | implementado |
| V-Sync (`[video] vsync`) | Fifo; con interpolación, Mailbox si D3D12 lo ofrece | X11 + NVIDIA ofrece Fifo, FifoRelaxed e Immediate, sin Mailbox. Sin V-Sync presenta con Immediate. Con V-Sync usa Fifo, y la interpolación queda en 60 | implementado: a 60, 59,82 FPS; a 120 sin V-Sync, 116,15 (igual que Windows, 116,0-116,7). Ver `fps_altos.md` |
| Ultrawide Hor+ (`[video] aspect_ratio`, `prime_widescreen.cpp`) | igual | igual: es código común sin rama de plataforma. Incluye la corrección del 12/11 (no activar viewports del juego; puntero escalado a los laterales) | comprobado 2026-11-12, repetición `hangar_uw21` (21:9, ventana sin bordes 1920x1027): 21:9 fuera de los vídeos y 16:9 durante ellos, el viewport de rayos X 500x200 aparece una sola vez al crearse (frame 5106) y no se dibuja, 59,03 FPS de media (una ventana a 50 en una carga) |
| Latencia DXGI | `IDXGISwapChain2` | no aplica (modos de presentación de Vulkan); la opción F1 "Single-frame present queue" se oculta | no aplica |
| API gráfica (F1 > Video) | Automático (Direct3D 12) / Direct3D 12 / Vulkan | Automático (Vulkan) / Vulkan: Dawn no tiene Direct3D en Linux y `main.cpp` ignora `d3d12` (usa Vulkan). Los textos de F1 sobre Windows (emparejar el Bluetooth, contador de GPU, cursor, idioma de las teclas) tienen su versión Linux | implementado |
| Cursor leído en el instante de KPAD | `GetCursorPos` | eventos SDL (hasta un fotograma más tarde) | diferencia conocida |
| Raíz de las continuaciones de hilos Prime | `GetCurrentFiber` | `HostContext::Current()` (libco) en todos los backends | implementado; el juego arranca |
| Salida de audio | WASAPI vía SDL | SDL; si el controlador elegido no tiene salida por defecto (PipeWire activo en un sistema PulseAudio, p. ej. Ubuntu 22.04) prueba los demás (ALSA → PulseAudio) | implementado; audio real comprobado |
| MSAA 2x/8x (opción F1 y recetas de la semilla grabadas en D3D12) | D3D12 los admite | el backend Vulkan de Dawn solo 1x/4x: 2x→1x, 8x→4x y recetas no compatibles no se precompilan | implementado (antes abortaba al arrancar) |
| Guardado de la caché monolítica de pipelines Vulkan | `PerformIdleTasks` buscado en `webgpu_dawn.dll` | llamada directa a `dawn::native::PerformIdleTasks` (Dawn enlazado estáticamente) | implementado: sin esto cada arranque recompilaba ~11.000 pipelines (>9 min, ~150 ms cada uno en NVIDIA) bloqueando el dibujado; ahora la precarga desde caché tarda ~65 s |
| `SDL_SyncWindow` en cada fotograma | inmediato | en X11 es una ida y vuelta al servidor y, con los bordes de KDE, una espera de 10 ms por fotograma; solo se llama tras un cambio de ventana pedido por el juego | implementado: de ~35-50 a 60 FPS estables (preparación del fotograma 13,7 → 2-4 ms) |
| Prioridad de las compilaciones de shaders (precarga y las que cubre el ubershader) | `SetThreadPriority` por compilación: `BELOW_NORMAL` para precarga/puenteadas, juego/GX/fotograma por encima de lo normal | sin `CAP_SYS_NICE` (`RLIMIT_NICE` 0) un hilo puede subir su nice pero no volver a bajarlo, y el juego no puede pasar de nice 0. Dos grupos fijos del mismo tamaño: compilaciones urgentes a nice 0 y precarga/puenteadas a nice 10 (mismas colas y límites de `render_policy.hpp`) | implementado, pendiente de comprobar en juego: con los seis hilos a nice 0 la generación bajaba a ~40 FPS durante la partida y a ~22-29 en la precarga |
| Validación SPIR-V de Dawn (`enable_spirv_validation`) | no aplica (D3D12 no genera SPIR-V) | desactivada en Release (se mantiene con `WII_COMPILED_VALIDATE_GPU`): validaba cada SPIR-V aunque viniera de la caché y era el 70 % de la precarga (muestras gdb). Cambiar el toggle cambia las claves de la caché de Dawn: el primer arranque tras actualizar recompila todo | implementado: precarga con caché caliente de 65-131 s a ~15 s (12.931 pipelines, 1,6 GB) |
| Caché de módulos de shader de Aurora | — | Dawn conserva el programa Tint (~1 MB) de cada módulo mientras la aplicación lo referencia; la caché los guardaba todos: ~11.000 módulos (>7 GB) en un arranque sin caché y la PC se congeló. Ahora guarda los 256 más recientes (afecta a todas las plataformas) | implementado: compilación completa sin caché en 256 s con 2,3 GB como máximo |
| Núcleos físicos (`in_play_compile_cap`) | `GetLogicalProcessorInformationEx` | listas distintas de `thread_siblings_list` (antes: lógicos / 2, erróneo sin SMT) | implementado |
| Icono de la ventana | recurso `prime_port.rc` (`MetroidPrime3PCPort.ico`) leído con `LoadImageW` | la entrada de 128×128 del mismo `.ico` se decodifica al compilar (`cmake/ico_to_rgba_source.py`, solo biblioteca estándar de Python) a píxeles RGBA enlazados en el ejecutable; `main.cpp` los pasa a Aurora (`SDL_SetWindowIcon`) | implementado |
| Herramientas de QA (`MKW_PRIME_QA_TOOLS`): F5/F7 volcado de dibujos, F4 imágenes intercaladas, F9 panel, F8 perfil de pilas | build de prueba con `-DMKW_PRIME_QA_TOOLS=ON`; F8 suspende hilos (`SuspendThread`/`GetThreadContext` + `StackWalk64`) | `build_prime_runtime.sh --qa`. F8 manda una señal de tiempo real (`tgkill`) a cada hilo, que registra su RIP y se desenrolla con `backtrace()`, en el mismo formato v3; `summarize_stack_profile.py` reconoce el ELF (base de carga, `nm`/`c++filt` del sistema). El fotograma y el presentador ya informan su TID real en Linux | implementado y comprobado: F8 automático de 10 s con 35.431 muestras de 5 hilos y 4 fallos; F7 guarda BMP, lista de dibujos y texturas |
| Vigilante de parones (diagnóstico F8, QA) | temporizadores de alta resolución + Toolhelp32 | — | pendiente (solo diagnóstico) |

## Primer arranque en Linux (2026-11-11)

Ubuntu 22.04, X11, RTX 3050 (Vulkan, driver 580), RVZ leído con `nod`: el juego llega a la pantalla de seguridad de la correa del Wiimote a ~55 FPS con la caché de shaders vacía (11.364 en compilación), audio por ALSA→PulseAudio, 97 entradas/salidas RSO y cambios de hilo del invitado sin errores. Ejecutable de 213 MB; necesita glibc 2.35 y `libpng16.so.16` del build (empaquetar para distribuir).

Correcciones que hizo falta aplicar: `data_sections_init_blobs.S` regenerado en el host (el de Windows es COFF con rutas `G:/`), MSAA no admitido por Vulkan, raíz de continuaciones sin fibras de Windows y selección de controlador de audio.

Las pantallas propias del port que sustituyen a las de la correa (`runtime/assets/texture_replacements/strap_screen`, 8 imágenes: RM3E01 inglés/francés/español y Trilogy R3ME01) las copia `build_prime_runtime.sh` junto al ejecutable, como hace `package_release.ps1` en Windows; el juego las instala en `UserData/texture_replacements` al arrancar (Aurora: "Indexed 8 texture replacements").

Rendimiento (RTX 3050, i7-4790, X11): 60 FPS estables. Precarga con caché caliente ~15 s (12.931 pipelines) con 55-60 FPS; sin caché (primer arranque o tras cambiar toggles de Dawn) ~4-5 min con caídas puntuales a 30-48 FPS y ~2,3 GB de memoria.

Configuración por defecto: `build_prime_runtime.sh` genera `Config.default.toml` con la plantilla de `package_release.ps1` (sin la sección ReShade); el juego la copia a `UserData/Config.toml` solo en el primer arranque. Sin ella faltaban `keyboard_icons`, vista con ratón y los ajustes de la versión publicada, y el juego mostraba los botones del Wiimote.

## Ejecutar y probar

```bash
cd /mnt/mp3port/builds/RM3E01_00_runtime_linux        # portable.txt: UserData/ vive aquí
./"Corruption_3 PC" --iso "/mnt/mp3port/iso/Metroid Prime 3 - Corruption (USA).rvz"
```

- El build de trabajo (`/mnt/mp3port/builds/RM3E01_00_runtime_linux`) es de prueba, con las herramientas de QA (`--qa`, F4/F5/F7/F8/F9), como los builds de prueba de Windows. Un paquete público se compila con `--public` en otro directorio.
  - F7 y F5 guardan en `UserData/Logs/captures`; también se piden creando un archivo `request` vacío allí.
  - F4 guarda 3 s de imágenes intercaladas junto a las reales en `UserData/Logs/captures/interp_<fecha>/` (o con un archivo `interp_request` vacío allí). Se analizan con `tools/interp_capture_check.py`. Es la única forma de ver un fallo que solo ocurre en las intercaladas. Ver [fps_altos.md](fps_altos.md).
  - F8 guarda en `UserData/Logs/profiles` y se resume con `tools/summarize_stack_profile.py`.
  - `WII_COMPILED_STACK_PROFILE_AT=<s>` graba 10 s sin intervención.
- Recompilar tras tocar el runtime o Aurora: `source /mnt/mp3port/env.sh; cmake --build /mnt/mp3port/builds/RM3E01_00_runtime_linux --target WiiCompiled --parallel 6` (de 1 a 3 minutos). `build_prime_runtime.sh` solo hace falta si cambian traducciones, RSO, hooks, shards, el `Config.default.toml` o las pantallas de la correa.
- Logs: `UserData/Logs/base_<epoch>_pid<PID>/console.log`. Líneas útiles:
  - `[present-latency] frames=N` cada 10 s (600 = 60 FPS).
  - `Pipeline prewarm finished: N pipelines in S s (Dawn blob cache: hits/lookups, stores)`: con la caché caliente, 100 % de aciertos y 0 stores.
  - `[pipeline-compile-summary]` durante la compilación.
- Una sola instancia: lanzar con un comando simple, `cd dir; ./juego ... & pid=$!` (nunca dentro de una cadena `&&` ni de una subshell, porque `$!` capturaría la subshell). Comprobar el PID antes de usar `kill`. Si queda una instancia viva, el usuario ve dos ventanas y las medidas no valen.
- Antes de lanzar una prueba, comprobar si el usuario tiene el juego abierto (`pgrep -af "Corruption_3 PC"`). Si hace falta para corregir errores o validar una corrección, se puede cerrar su instancia sin preguntar (directiva del usuario, 2026-11-11); avisar en la respuesta.
- Pruebas pesadas (caché vacía, cambios de memoria o de hilos): lanzar junto al juego `tools/linux_diag/watchdog.sh PID LOG`, que registra la memoria cada segundo y cierra el juego si quedan menos de 1,5 GB libres. Una prueba sin él congeló la PC del usuario y obligó a reiniciar (2026-11-11).
- Nunca capturar la ventana raíz ni el escritorio para ver el juego: expuso ventanas privadas del usuario. Usar la captura del juego o pedirla al usuario.

## Metroid Prime Trilogy USA (R3ME01) en Linux (2026-11-13)

Mismo diseño que en Windows ([trilogy_r3me01.md](trilogy_r3me01.md)): un ejecutable por DOL, junto a `Corruption_3 PC`, con el mismo `UserData`. `Corruption_3 PC` con un disco R3ME01 arranca `Corruption_3 Trilogy Menu`; el menú lanza `Corruption_3 Trilogy MP3` al elegir MP3, y MP3 vuelve al menú.

```bash
./"Corruption_3 PC" --iso "<Metroid Prime Trilogy (USA).rvz>"   # o directamente ./"Corruption_3 Trilogy Menu" --iso ...
```

Construcción (sin la cadena de Windows de `dtk`/extracción: se reutilizan de `titles/<título>/` de la copia de Windows `address_map.json`, `dtk/`, `extract/`, `functions.txt` y la traducción base `generated/` sin `build_shards`/`runtime_hooks`; `titles/` está fuera de Git):

```bash
source /mnt/mp3port/env.sh && cd $MP3PORT/src/recomp      # con el build de RM3E01 hecho (reutiliza sus _deps)
for t in R3ME01_MP3 R3ME01_FE; do
  python3 -B tools/trilogy/make_address_map.py $t          # si el runtime usa direcciones nuevas
  python3 -B tools/trilogy/make_title_tree.py $t
  python3 -B tools/trilogy/audit_native_collisions.py $t
  python3 -B tools/trilogy/build_title.py $t               # RSO, reparaciones, hooks, blobs de datos, shards, configure (QA; --public sin QA)
  cmake --build titles/$t/work/recomp/build/${t}_runtime --target WiiCompiled --parallel 7
done
python3 -B tools/trilogy/install_title_exes.py             # copia a builds/RM3E01_00_runtime_linux (o MP3_BUILD_DIR)
```

- Si solo cambia el runtime: `make_title_tree.py` y `audit_native_collisions.py` de cada título, `cmake --build` e `install_title_exes.py`. **`make_title_tree.py` copia el runtime y el overlay en ese momento**: hay que volver a pasarlo tras cada cambio, o el build compila la copia vieja.
- Diferencias con Windows: `make_title_tree.py` enlaza con symlinks (en Windows, `mklink /J`); `build_title.py` usa `dotnet` del PATH con `--no-incremental`, regenera `data_sections_init_blobs.S` en el host (como `build_prime_runtime.sh`) y configura como `build_prime_runtime.sh`. Sin cortina al cambiar de ejecutable: la ventana se cierra y se abre otra. `--iso` se pasa de un ejecutable al siguiente (en Windows no; ahí lee `[paths] iso_path`).
- El mapa de direcciones se regeneró aquí: añade solo las tres direcciones del puntero en ultrawide (`prime_widescreen.cpp`, 12/11); las demás coinciden con las de Windows. Pipeline: MP3 205 switches y menú 203 sin casos perdidos; `ScriptGUIScreenFrontEndUI` de MP3 no enlaza, como en Windows.

## No romper lo que funciona

Cada punto describe un comportamiento verificado; cambiarlo exige volver a medir.

| Lugar | Qué debe seguir así | Qué pasa si se rompe |
|---|---|---|
| `aurora-main/lib/webgpu/gpu.cpp`, `serialize_pipeline_caches` | rama Linux que llama a `dawn::native::PerformIdleTasks` | la caché Vulkan no se guarda y cada arranque recompila (>9 min) |
| `gpu.cpp`, toggles del dispositivo | `vulkan_monolithic_pipeline_cache` activo; `enable_spirv_validation` desactivado en Release | cualquier toggle nuevo o retirado cambia las claves de la caché de Dawn y el siguiente arranque recompila todo (~4-5 min); la validación SPIR-V multiplica la precarga por 4-8 |
| `aurora-main/lib/gx/pipeline.cpp`, `MaxCachedShaderModules` | la caché de módulos de shader está acotada (256, LRU) | Dawn retiene ~1 MB de programa Tint por módulo vivo: más de 7 GB en un arranque sin caché y la PC se congela |
| `aurora-main/lib/gfx/pipeline_cache.cpp`, `WorkerTier` | en Linux, un grupo urgente a nice 0 y uno de precarga/puenteadas a nice 10; juntos no superan `pipeline_worker_count()` | sin bajar la prioridad, los FPS caen mientras compila; sin el tope, se duplican los hilos que compilan a la vez. Un hilo sin `CAP_SYS_NICE` no puede volver a bajar su nice: no cambiar la prioridad por compilación como en Windows |
| `aurora-main/include/aurora/host_cores.h` (Linux) | `keep_off_game_core` usa `process_affinity_mask()`, capturada antes de restringir ningún hilo; `prefer_game_core` no fija el hilo del juego | los hilos creados por el hilo del juego heredan su núcleo, y el GX, el decodificador y la compilación se amontonan en él: 30-50 FPS |
| Prioridades en Linux (`host_threads.h`, `fifo.cpp`, `aurora.cpp`, `main.cpp`) | juego, GX, decodificador y fotograma piden prioridad alta por SDL/RealtimeKit; no volver a `setpriority(-5)`, que falla en silencio | esos hilos compiten a nice 0 con el escritorio y la compilación urgente |
| `aurora-main/lib/window.cpp`, `SDL_SyncWindow` | en Linux solo tras un cambio de ventana pedido (`request_window_sync`) | en X11/KDE cuesta unos 10 ms por fotograma (~35-50 FPS) |
| `tools/build_prime_runtime.sh` | copia las 8 pantallas de la correa y genera `Config.default.toml` a partir de la plantilla de `package_release.ps1` | vuelven las pantallas del Wiimote o los botones del Wii en lugar de los iconos de teclado. La configuración por defecto se edita en `package_release.ps1`, nunca en una copia aparte |
| `runtime/cmake/PublicProducts.cmake` + `ico_to_rgba_source.py` | el icono de Linux sale del mismo `MetroidPrime3PCPort.ico` | la ventana queda sin icono |
| `UserData/Config.toml` | el juego lo crea una vez a partir de `Config.default.toml` | un `Config.toml` antiguo sin las claves de la versión publicada desactiva funciones; hacer una copia de respaldo antes de cambiarlo |
| Código común con Windows | las diferencias van bajo `#if defined(__linux__)` / `_WIN32`; los cambios comunes se documentan en esta página. Una cabecera que necesita código común va fuera de esos bloques | se rompe el build o el comportamiento de Windows, que no se puede compilar desde Linux. Ejemplo, 0.1.8: `<aurora/imgui.h>` estaba bajo `__linux__` en `settings_overlay.cpp` y el tamaño de los paneles no compilaba en Windows (corregido en `68456da3`) |

Otras reglas del entorno:
- No instalar `libjack-dev` (desinstala el audio de Ubuntu Studio).
- No hacer commits en el `.git` anidado de `third_party/WiiCompiled`.
- La imagen de disco es de solo lectura, y no se publican datos del disco, claves ni partidas.
- ReShade queda fuera de Linux por decisión del usuario.

## Mandos que el kernel no reconoce (8BitDo Ultimate 2C 2,4 GHz, 2026-11-12)

En modo X-input, el receptor del 8BitDo Ultimate 2C (`2dc8:310a`) expone el mando como interfaz Xbox 360: clase `ff`, subclase `5d`, protocolo `01`. El driver `xpad` de kernels antiguos (5.15) no conoce ese ID y deja la interfaz sin driver. Solo aparecen el "teclado" y el "ratón" del receptor, y ni SDL ni el juego ven un mando. Con el mando apagado, el receptor se presenta como `2dc8:301c` ("8BitDo IDLE").

- **Comprobar:**
  - `lsusb` muestra el receptor.
  - `ls /dev/input/js*` no muestra nada.
  - En `/sys/bus/usb/devices/<puerto>:1.0/` no hay driver.
- **Arreglo (necesita `sudo`, lo ejecuta el usuario):**

  ```bash
  sudo modprobe xpad
  echo 2dc8 310a | sudo tee /sys/bus/usb/drivers/xpad/new_id
  # permanente: regla udev que repite lo anterior al conectar el receptor
  echo 'ACTION=="add", SUBSYSTEM=="usb", ATTR{idVendor}=="2dc8", ATTR{idProduct}=="310a", RUN+="/sbin/modprobe xpad", RUN+="/bin/sh -c '"'"'echo 2dc8 310a > /sys/bus/usb/drivers/xpad/new_id'"'"'"' | sudo tee /etc/udev/rules.d/99-8bitdo-ultimate-2c.rules
  sudo udevadm control --reload-rules
  ```

- **Resultado:** aparece como "Generic X-Box pad" (`/dev/input/js0`, con ACL `uaccess` para el usuario). SDL 3.4 le aplica el mapeo Xbox estándar, y todos los botones, gatillos y sticks llegan con su nombre.
- **Verificación:** se hizo con un programa de prueba enlazado al mismo `libSDL3.a` del build, que imprime los eventos de gamepad.
- **Configuración:** si el mando no respondía cuando se intentó mapearlo, revisar `[prime_pad]` en `Config.toml`. Ahí quedó `a = ["guide"]`, es decir, disparar y confirmar en el botón Home, y por eso parecía que el mando no hacía nada en los menús.

## Diagnóstico (`tools/linux_diag`)

- **Muestreo de pilas sin `perf`** (en Ubuntu `ptrace_scope=1`):
  - Compilar `ptracer.c` (`gcc -O2 -shared -fPIC -o ptracer.so ptracer.c`).
  - Lanzar el juego con `LD_PRELOAD=.../ptracer.so`.
  - Tomar varias muestras con `gdb -p PID -batch -ex "thread apply all bt 25"` y agruparlas por función.
  - Por este método se encontró la validación SPIR-V. Guardar `ptracer.so` fuera de `/tmp`, que se vacía al reiniciar; si falta, `LD_PRELOAD` falla sin avisar y `gdb` no puede enganchar.
- **Memoria** (no hay heaptrack ni valgrind):
  - `alloctrack.c` es una biblioteca para `LD_PRELOAD` que agrupa por pila de 8 marcos los bloques vivos de 16 KiB o más, y los `mmap` anónimos de 256 KiB o más.
  - Cada 20 s escribe en `ALLOCTRACK_OUT` las pilas principales y el mapa de módulos. Las direcciones se resuelven con `addr2line -f -C -e "Corruption_3 PC" <dirección - base>`.
  - Por este método se encontró la retención de programas Tint.
  - `MALLOC_ARENA_MAX=2` sirve para descartar que el crecimiento sea fragmentación de glibc.
- **`watchdog.sh`**: ver «Ejecutar y probar».
- **`qa_replay.sh NOMBRE [ETIQUETA] [VAR=valor…]`**: equivalente de `qa/qa_replay.ps1`.
  - Repite una grabación de QA (las privadas viven en el árbol de Windows, `recomp/qa/recordings`) con un perfil aparte (`/mnt/mp3port/builds/qa/profile`), que comparte la caché de shaders, y con el vigilante de memoria.
  - Imprime los FPS por ventana. Necesita un build `--qa`.
  - Para A/B de rendimiento: `hangar_1x_window`, unos 6,5 minutos.
  - Resultados en `/mnt/mp3port/builds/qa/runs`.
- **`qa_record.sh --launch | NOMBRE [NOTAS] | --stop | --status`**: equivalente de `qa/qa_record.ps1`. Graba una sesión para `qa_replay.sh` (misma carpeta de grabaciones). Con `MP3_BUILD_DIR` se elige el build cuya partida guardada sirve de punto de partida.
- **`thread_cpu.sh [PID]`**: tiempo de CPU por hilo cada 5 s. No mide el trabajo del hilo del juego, porque su bucle ocioso da vueltas esperando el retrazado.
- **`play_variant.sh ETIQUETA [sección.clave=valor | VAR=valor ...]`**: partida a mano con una configuración distinta en un perfil desechable. Guarda `console.log`, perfiles F8 y `gpu.csv` en `/mnt/mp3port/builds/qa/manual/`. `PROFILE_BELOW_FPS=0` evita el F8 automático; el F8 manual dura 120 s.
- **Interruptores de las mejoras de CPU del 26/11/2026** (ver `rendimiento_cpu_pendiente.md`):
  - `WII_COMPILED_PRIME_GX_BATCH=0`: bloques del FIFO uno a uno.
  - `-DMKW_NO_INLINE_GATHER=1`: sin escritura en línea en la tubería de GX.
  - `MP3_CTX_FLUSH_ELISION` y `MP3_PROVEN_RAM_ACCESSES` en `build_prime_runtime.sh`.
  - Opción del traductor `--nonvolatile-reload-elision off|elide|verify`.
- **Hilos y núcleos en vivo**: `grep Cpus_allowed_list /proc/PID/task/*/status` y `voluntary_ctxt_switches` por hilo. Así se encontró el núcleo compartido.
- **Análisis de F8 con libc**: `nm -D` no tiene las funciones internas de libc. Para un desplazamiento concreto, `gdb -batch -ex "info symbol 0x…" /lib/x86_64-linux-gnu/libc.so.6`: por ejemplo, el retorno del `syscall` futex dentro de `pthread_cond_signal`.

## Revisión Windows → Linux de reparto de CPU/GPU (2026-11-11)

Funciones de Windows que influyen en el rendimiento y su estado en Linux:

- Núcleo reservado y afinidades: corregido (ver la tabla).
- Prioridades de hilos: equivalente por RealtimeKit.
- Prioridad por compilación: dos grupos fijos.
- Núcleos físicos: equivalente.
- Temporizadores de alta resolución (`CreateWaitableTimerExW` + `timeBeginPeriod`) en el ritmo VI y la presentación: no hace falta nada en Linux, porque `sleep_until` usa hrtimers. El kernel lowlatency tiene un margen de temporizador de 50 µs que absorbe la espera activa final.
- Opciones de compilación: iguales en las dos plataformas (`-O3`, perfil x86-64-v3).
- Sin equivalente por ahora, sin efecto en los FPS de juego:
  - observador de refresco DXGI (`display_refresh.cpp`, solo para la interpolación de fotogramas);
  - cola de presentación DXGI;
  - vigilante de parones F8 (diagnóstico).
- Sistema: Turbo Boost desactivado en este PC (`intel_pstate/no_turbo`).

## Pendiente

- QA del usuario: mando (iconos Xbox/PlayStation), ratón, F1/F9/F12, logros, Wayland.
- Cambios comunes del 15/11/2026 sin compilar ni probar todavía en Linux (ver "Formatos de disco, aviso de shaders y datos nuevos del informe" en [publicacion_github.md](publicacion_github.md)): solo `.iso`/`.rvz` (el filtro del diálogo SDL lleva las dos grafías, `iso;rvz;ISO;RVZ`), aviso rojo durante la generación de shaders, líneas nuevas del log y del informe F12. Tras `git pull`, recompilar `WiiCompiled` y comprobar: el aviso con la caché vacía (con el vigilante de memoria), F12 y que un `.wbfs` se rechaza.
- Caídas a 30-48 FPS durante una compilación sin caché (solo en el primer arranque). Volver a medirlas con la corrección de núcleos: los trabajadores de compilación también estaban en el núcleo del juego.
- El Turbo Boost del i7-4790 está desactivado en este sistema (`/sys/devices/system/cpu/intel_pstate/no_turbo` = 1): 3,6 GHz fijos frente a hasta 4,0 en Windows. Es un ajuste del sistema o de la BIOS, no del port.
- Wiimote por Bluetooth.
- Ocultar MSAA 2x/8x en Vulkan.
- Vigilante de parones F8.
- Empaquetado: ver "Paquete de Linux v0.1.7". Falta el lanzador `.desktop` con el icono, probar el complemento con un disco de Trilogy en Linux y la subida desde `publish_release.ps1`.

## Auditoría Windows → Linux (2026-11-16)

Revisión de los bloques `_WIN32` sin rama para Linux en `runtime/` y `aurora-main/` (43), de los cambios de plataforma desde la sincronización del 11/11 y del contenido de los dos paquetes v0.1.7. Corregido: medición del refresco (apartado siguiente), fuente del HUD e idioma del aviso de vista con ratón. Idénticos en los dos paquetes: pantallas de la correa, semilla de shaders (`3e1db0f4…`), `dsp_coef.bin` y `Config.default.toml` (salvo la sección `[reshade]`). Lo demás que sigue solo en Windows, a propósito o sin equivalente necesario: ReShade (decisión del usuario), la cola de presentación de DXGI (no aplica a Vulkan), Direct3D 12 / DXC, el diálogo y la consola de Windows, la memoria de invitado con marcadores de `VirtualAlloc2` (Linux tiene su propio mapeo), la lectura exacta de DXGI del QA (`WII_COMPILED_QA_DISPLAY_CADENCE`), RenderDoc/Tracy y el vigilante de parones del QA (pendiente). Diferencia conocida que se mantiene: el puntero en menús se lee de los eventos de SDL (hasta un fotograma más tarde que `GetCursorPos`); leerlo del servidor X en cada lectura del mando añadiría una ida y vuelta al hilo del juego.

## Medición del refresco en Linux (2026-11-16)

En Linux no se medía el refresco del monitor (`display_refresh.cpp` era solo de Windows), así que no funcionaban "Follow the monitor's refresh" ni "Sync the 60 images to the monitor's refresh", ni la línea "Seen / uneven" del contador del build de prueba, aunque F1 los mostraba. La velocidad del juego no cambia: sin medición va a 59,94 Hz con su reloj, como la consola. Lo que se pierde es solo la fluidez extra (imágenes repetidas o saltadas cuando el monitor no va a 59,94).

Ahora el observador tiene en Linux dos fuentes, cargadas por `dlopen` (sin dependencias nuevas para arrancar), elegidas en este orden:

1. **X11 Present** (`libxcb-present.so.0`): `PresentNotifyMSC` sobre la ventana del juego termina en el vblank siguiente del monitor donde está, y el evento trae la hora del vblank (UST, µs de `CLOCK_MONOTONIC`). Es la fuente de los drivers Mesa (AMD, Intel, nouveau) en X11 y XWayland, y por tanto la de **Steam Deck** (gamescope ejecuta los juegos en XWayland). Solo se aceptan vblanks con UST.
2. **`GLX_SGI_video_sync`** (driver propietario de NVIDIA) en una ventana oculta propia (1×1, sin mapear): precisa (6-25 µs). Solo con un monitor, porque **siempre sigue al primer dispositivo de NVIDIA** (`__GL_SYNC_DISPLAY_DEVICE` no la cambia; solo cambia los intercambios de buffers).

Mediciones en el PC del usuario (RTX 3050, driver 580, X11, HDMI-0 a 120 Hz + DVI-D-0 a 59,95 Hz, KWin sin composición):

| Fuente | Resultado |
|---|---|
| X11 Present | UST = 0; avisos repartidos por todo el periodo (±4 ms a 120 Hz) y 11 de 600 perdidos: NVIDIA no da vblanks reales por Present. Se rechaza |
| DRM `drmWaitVBlank` | "Operation not supported" (nvidia-drm sin modeset) |
| `glXWaitVideoSyncSGI` | 59,953 Hz, 20-25 µs rms, en cualquier posición de la ventana y con cualquier `__GL_SYNC_DISPLAY_DEVICE`: siempre el DVI |
| Intercambios GLX con V-Sync en ventana sin mapear + `__GL_SYNC_DISPLAY_DEVICE` | Sigue al monitor pedido (120,00 Hz), pero la variable se lee una vez por proceso, `glFinish` gasta un núcleo entero y con `__GL_YIELD=USLEEP` (5 % de CPU) la medición se vuelve irregular (95-386 µs rms, picos de 2,4 ms). Descartado |

En el juego (build de prueba, `WII_COMPILED_QA_REFRESH_GLX=1` fuerza la fuente GLX con varios monitores):

- Ventana en el HDMI a 120 Hz: GLX se engancha a "119,914 Hz": es el DVI (2 × 59,955) tomado como medio periodo de 120, dentro de la tolerancia del 1 %. **Comparar la frecuencia no protege del monitor equivocado**; por eso GLX solo con un monitor.
- Ventana en el DVI: `presents aligned ... 59.954 Hz, jitter 6 us`, `[refresh-lock] ... 1 refresh(es) of 59.954 Hz per frame (+0.023 % against the console's 59.940)` y `[display-cadence-est] presents=600 never_seen=0 held_refreshes=0`: el contador muestra "Seen: 60 uneven: 0".
- Configuración normal (dos monitores): Present sin UST → GLX no permitido → `no precise source ... presents stay on the game's schedule at the console's speed`.

Por tanto, en el PC del usuario con los dos monitores no hay medición (igual que antes). Con un solo monitor encendido, o con la ventana en el primer dispositivo de NVIDIA, funciona como en Windows. Sin probar: Mesa/AMD/Intel, Steam Deck y XWayland (no hay hardware aquí).

Pendiente: **Wayland nativo** (sesiones GNOME/KDE en Wayland, donde SDL3 usa Wayland). La fuente correcta es `wp_presentation` (hora exacta de cada imagen mostrada y periodo del monitor), sobre la superficie de SDL con una cola de eventos propia; hace falta generar el protocolo con `wayland-scanner`.

`window.cpp` guarda en el hilo principal la ventana X11, el monitor de la ventana, su periodo (numerador/denominador de SDL) y el número de monitores, para que el observador los lea sin llamar a SDL desde otro hilo.

## Build de captura de rendimiento (2026-11-17, issue #17)

Para medir en la PC de un jugador (Ryzen 7 8845HS + Radeon 780M, 40 FPS en Olympus/Norion con la 0.1.7 de Linux) sin darle el build de QA. Opción de CMake `MKW_PRIME_PERF_CAPTURE` (solo Linux, desactivada por defecto), independiente de `MKW_PRIME_QA_TOOLS`:

- **F8** graba 60 s y al terminar guarda solo un reporte F12 (`UserData/Reports/report_*.zip`) que incluye `performance/stack_profile_*.txt.gz`.
- CPU: el muestreador de Linux de `stack_profiler.cpp` (tgkill + `backtrace`) sobre los hilos del juego, GX, decodificador, fotograma y presentador, a ~500 barridos/s y en gzip (zlib del sistema). 60 s en la pantalla de título: 0,6 MB.
- GPU: `gpu_timing.cpp` mide solo mientras dura la captura. Escribe `[gpu-time]` (juego/copias/postproceso) cada segundo y `[gpu-pass]` con cada pasada de postproceso por su etiqueta (SSAO, reflejos, sombras de contacto...). En este build el dispositivo siempre pide `TimestampQuery`, lo que puede invalidar la caché de Dawn de otra instalación: instalarlo en una carpeta aparte.
- Sistema: `[perf-sys]` cada segundo (FPS, `gpu_busy_percent`, `pp_dpm_sclk/mclk`, potencia y temperatura de la GPU por hwmon, frecuencia media y máxima de la CPU, carga total). En `system.txt` y al empezar: gobernador, EPP, `platform_profile`, corriente/batería, nivel DPM y perfil de energía de amdgpu, memoria VRAM/GTT. La carga de GPU solo existe en amdgpu: en NVIDIA sale `gpu_busy=n/a`.
- El log se identifica con `(performance capture build)`. `package_release_linux.sh` lo rechaza en una versión normal; con `--perf-capture` lo exige, solo empaqueta el archivo principal (`...-perf-capture-linux-x86_64.tar.gz`, sin Trilogy) y añade `README - PERFORMANCE CAPTURE.txt`. Sigue rechazando la marca de QA y los demás diagnósticos.
- `summarize_stack_profile.py` lee el `.txt.gz` directamente. Los símbolos salen del binario del paquete (`--strip-debug` conserva `.symtab`).

Cómo se generó (sin un build completo: solo se recompilan Aurora y el runtime, 92 pasos):

```bash
source /mnt/mp3port/env.sh; B=$MP3PORT/builds/RM3E01_00_runtime_linux_public
cd $B && cmake -DMKW_PRIME_PERF_CAPTURE=ON . && cmake --build $B --target WiiCompiled --parallel 6
cd $MP3PORT/src && recomp/tools/package_release_linux.sh --perf-capture --build-dir $B --out <dir> --publish <copia de Windows>/publish
cd $B && cmake -DMKW_PRIME_PERF_CAPTURE=OFF . && cmake --build $B --target WiiCompiled --parallel 6   # volver al público
```

Probado con el paquete descomprimido en una carpeta nueva (RTX 3050, X11): precarga en 65 s con caché vacía, F8 en la pantalla de título, 122.903 muestras en 60 s, líneas `[gpu-time]`/`[gpu-pass]`/`[perf-sys]` cada segundo, reporte de 1,1 MB creado y abierto solo, resumen del perfil correcto. Paquete: `dist_test/Corruption_3-PC-v0.1.7-perf-capture-linux-x86_64.tar.gz` (85 MB) en el árbol de Windows. Primera prueba del usuario (dos capturas en partida, RTX 3050, 1080p) y correcciones:
- `[gpu-pass]` acumulaba las sumas de cada segundo (al reiniciar solo se ponía a cero el número de etiquetas): medias de 28 → 60 → 93 ms, mayores que el peor fotograma. Corregido.
- `[perf-sys]` arrastraba el contador de fotogramas de la captura anterior (`presents=9600`) y contaba por intervalos de duración variable (56-57 frente a 60). Ahora da `fps` por segundo real y, además, `worker_encode_ms_per_s` y `worker_wait_gpu_ms_per_s` (tiempo de `begin_frame_impl`, que espera a que la GPU libere los búferes): la prueba directa de un límite de GPU.
- El reporte solo incluye la captura que lo generó (antes copiaba también las anteriores de la sesión).
- Datos útiles de esa prueba: GPU 8,4-9,1 ms por fotograma (juego ~3,4, postproceso ~4,9, copias 0,2). Los efectos cuestan más que el juego. La captura baja un ~1,5 % los fotogramas (587-593 frente a 600 cada 10 s). En el perfil de CPU, las esperas aparecen como `libc.so.6` en la vista propia; quién espera se ve en la vista inclusiva (`--tid`). Orden de la línea `threads`: juego, GX, decodificador, fotograma, presentador.

Pendiente: la captura del reportero.

## RecompLauncher y nombre del complemento (2026-12-01, issue #29)

Desde la v0.1.9, `package_release_linux.sh` copia `publish/recomplauncher.json` junto a `Corruption_3 PC` en el `.tar.gz` principal, y el complemento se llama `Corruption_3-PC-vX.Y.Z-linux-x86_64-Trilogy-addon.tar.gz`. Con el nombre anterior, RecompLauncher instalaba en Linux el complemento en lugar del juego. La carpeta raíz del `.tar.gz` se mantiene: el lanzador la quita. Detalles y fuentes en "RecompLauncher (issue #29, 1/12/2026)" de `publicacion_github.md`.

## Paquete de Linux v0.1.8 (2026-11-26)

Generados en `$MP3PORT/dist` y copiados a `dist/` del árbol de Windows. **Publicados el 27/11/2026** (ver `publicacion_github.md`). Al publicar se cambiaron en Windows el README y el CHANGELOG del principal, que pasó a `51a73d27959ceeba27a226c8b605f87cfc0a75d5eb7e4978c8db0c42c744d89a`. Los demás miembros quedaron byte a byte iguales y con los mismos permisos. El complemento se subió tal cual. VirusTotal: 0 detecciones en los dos archivos y en los tres binarios (63 motores).

| Archivo | Tamaño | SHA-256 |
|---|---|---|
| `Corruption_3-PC-v0.1.8-linux-x86_64.tar.gz` | 79 MB | `b6d84593dd7dfcc71277e31c695c8874fbd245153a5228777c80bcc15f36a701` |
| `Corruption_3-PC-v0.1.8-Trilogy-addon-linux-x86_64.tar.gz` | 112 MB | `0735e37f61900db85ab2a36e6cbc3b51e393ba72617bd82ad29332b442a2d5cd` |

- Contenido: `f2939aaf` (C1-C4 de CPU, tamaño de los paneles, ratón ±80°, textos) con `PRIME_PORT_VERSION` 0.1.8. CHANGELOG de `publish/` con su sección `## v0.1.8`.
- Mismos comandos que la 0.1.7 (abajo). Los dos de Trilogy se recompilaron y ya llevan la fuente del HUD.
- **`--out` siempre en ext4** (`$MP3PORT/dist`), nunca directamente en `dist/` del árbol de Windows. En NTFS los permisos no se guardan, y el `.tar.gz` sale con todo en 777. Copiar después el `.tar.gz` y el `.sha256`.
- `build_trilogy.py --public` volvió a fallar dos veces con `ref/Translator.Core.dll` no encontrado (`--no-incremental` de `RsoRuntimeTranslator`). Ejecutar ese `dotnet build` a mano desde `titles/R3ME01_MP3/work` funcionó, y el tercer intento del script también.
- Comprobado:
  - `sha256sum -c` en `dist/`;
  - permisos 644/755;
  - `ldd` de los tres binarios desde la carpeta del jugador (principal + complemento): solo glibc, libstdc++, libgcc_s, libm, zlib y la libpng incluida (RUNPATH `$ORIGIN`);
  - arranque de 60 s con el RVZ USA: `Corruption_3 PC 0.1.8 linux` sin "(test build)", `readonly=1`, presentando, sin errores.
- Sin probar: partida completa con el paquete, y el complemento con un disco de Trilogy.

## Paquete de Linux v0.1.7 (2026-11-16)

Dos `.tar.gz` de la misma versión, como en Windows (ver "Dos archivos por versión" en [publicacion_github.md](publicacion_github.md)), copiados a `dist/` del árbol de Windows junto a los zips:

| Archivo | Tamaño | SHA-256 |
|---|---|---|
| `Corruption_3-PC-v0.1.7-linux-x86_64.tar.gz` | 83 MB | `012945aac0a78d55d6d3dc14831a7edac026187a2f5235ceef1e32742310e9df` |
| `Corruption_3-PC-v0.1.7-Trilogy-addon-linux-x86_64.tar.gz` | 111 MB | `2a5055bb8df72c58c5928ad3641118329d7d4ea64dab00f2b0dbb86c83820445` |

Publicados el 17/11/2026 (los SHA-256 de arriba son los subidos). Los archivos copiados a `dist/` eran de un empaquetado posterior al anotado aquí, del 16/11 hacia las 15:15, y se comprobaron en Windows con `sha256sum -c`: versión 0.1.7 pública, sin QA, con la comprobación de versión del complemento y con la medición del refresco. Al publicar, en el principal se sustituyeron en Windows README.md, CHANGELOG.md y docs/troubleshooting.md por los definitivos de `publish/`; los demás miembros quedaron byte a byte iguales, con los mismos permisos. **Pendiente para el próximo paquete:** los dos binarios de Trilogy de este complemento no contienen la fuente del HUD de `14c37859` (no aparece `[mouse-look-hint] HUD font`), así que en Trilogy el aviso de la vista con ratón sale con la fuente por defecto. Se compilaron antes de ese commit. Rehacer `build_trilogy.py --public` antes de empaquetar.

Cómo se generó (a299bb13 + los cambios de este apartado y la medición del refresco, caa9a658, y la fuente e idioma del HUD, 7f63b34a; regenerado el mismo día):

```bash
source /mnt/mp3port/env.sh && cd $MP3PORT/src
recomp/tools/build_prime_runtime.sh -j 6 --public --build-dir $MP3PORT/builds/RM3E01_00_runtime_linux_public   # ~1 h, 14.625 pasos
cd recomp && MP3_BUILD_DIR=$MP3PORT/builds/RM3E01_00_runtime_linux_public python3 -B tools/trilogy/build_trilogy.py --public && cd ..
recomp/tools/package_release_linux.sh --build-dir $MP3PORT/builds/RM3E01_00_runtime_linux_public --out $MP3PORT/dist \
  --publish <copia de Windows>/publish
```

- **libpng y RUNPATH.** Los binarios llevaban RUNPATH absoluto al build (`.../_deps/png-build`): en otra máquina habrían usado la libpng del sistema o fallado. Ahora `PublicProducts.cmake` enlaza en Linux con RUNPATH `$ORIGIN` y copia `libpng16.so.16` junto al ejecutable (también en el build de pruebas, al reconfigurar). El script rechaza un RUNPATH distinto de `$ORIGIN` y cualquier librería resuelta desde el build; las únicas dependencias del sistema son glibc ≥ 2.35, libstdc++, libgcc_s, libm y zlib (Vulkan, audio, libcurl y libsecret van por `dlopen`).
- Otras correcciones del script: incluye `cacert.pem` (el build lo deja junto al ejecutable para mbed TLS); opción `--publish` porque `publish/` solo está en la copia de Windows; `sort` con `LC_ALL=C` (con el idioma del sistema, `Menu` quedaba antes que `MP3` y fallaba la comprobación del complemento); permisos 644 para todo lo que no sea ejecutable o librería (lo copiado de NTFS llegaba con `x`).
- `build_trilogy.py --public` falló la primera vez justo después del build de RM3E01: `RsoRuntimeTranslator` no encontraba `Translator.Core/obj/Release/net8.0/ref/Translator.Core.dll` (carpeta `ref/` vacía en el traductor compartido por enlace simbólico). Repetir el `dotnet build` lo resolvió; si vuelve a pasar, relanzar.
- Los títulos de Trilogy (`titles/R3ME01_*/work/recomp/build`) quedan configurados sin QA. Para volver a los de prueba: `build_trilogy.py --configure-only` y `install_title_exes.py`.
- Comprobado: `sha256sum -c`, contenido (principal sin Trilogy; complemento con sus 5 archivos), `ldd` de los tres binarios desde la carpeta del jugador (principal + complemento descomprimido encima) y arranque del paquete con `--iso` del RVZ USA: `Corruption_3 PC 0.1.7 linux` sin "(test build)", `[prime-iso-open] id=RM3E01 ... readonly=1`, 219 archivos indexados, semilla de 10.066 recetas, 51 iconos de teclado. Se cerró a los ~40 s, durante la generación de shaders. Sin probar: partida completa con el paquete y el complemento con un disco de Trilogy (no hay imagen R3ME01 en `/mnt/mp3port/iso`).
- Revisar las 101 funciones en que difiere el traductor actual.
- Hacer el pipeline autosuficiente (hoy necesita archivos del árbol de Windows).
- El comentario de `[paths]` en la configuración por defecto muestra una ruta de Windows.
