# Correcciones de los textos traducidos (discos USA)

13 de noviembre de 2026. Corruption USA (RM3E01) y Trilogy USA (R3ME01) traen las tablas STRG en
inglés, alemán, francés, español e italiano (`ENGL JAPN GERM FREN SPAN ITAL`; la japonesa repite el
inglés). Algunas cadenas se quedaron en inglés y otras tienen erratas. El port las corrige al vuelo,
leyendo siempre el disco USA del jugador. La ISO no se modifica, no se extrae nada para jugar y el
código no lleva texto del juego.

## Qué se corrige

Con `[prime] language` en `german`, `french`, `spanish` o `italian` (F1 > Language). En inglés no
cambia nada.

| Disco | Idioma | Cadenas | Qué |
|---|---|---|---|
| Corruption | español | ~120 | Frases en inglés ("Gracias por tu ayuda, Samus. The blast doors are down…", "Toggle Bookmark", "Restore Default", "INFORMATION:" en cuatro registros de misión, "[ Bonus Gallery ]", Locked/Stop/Play/View en la galería, títulos del registro "Red Phaazoid" y "Phazite Armored Trooper", "Punto de Enganche Point", "Stick de Control"), ~60 erratas (Phazee, Bryo, Cieloab, enegía, regaloGift, arms…) y un icono de recompensa sobrante |
| Corruption | alemán | ~95 | ~80 erratas (Verteidgungssystems, Voteil, Föderarion, Wilkommen…), "Morphology:", "Extras-Menu", Hussar, el título de Aurora-Einheit 242 (llevaba "Advanced Aerotrooper") y un `&push;` que faltaba |
| Corruption | francés | ~45 | Erratas (recommendé, Puit, piel d'énergie, platefrome, sécuríté…) y "Gragnol Adult" |
| Corruption | italiano | ~50 | Textos enteros en inglés: dos entradas del registro (Scudo Raggi multiblocco / fisso), el aviso de guardar al final de la partida, "file de una versión anterior", el terminal sin energía, "Data moved to Logbook…", "Energy Cell", "Vehicle:", "Cavern Metroid", "Press", "Hold", Stop/Play; erratas (antiaree, Phazee, acciacio…) y dos iconos equivocados |
| Trilogy (menú) | los cuatro | ~110 por idioma | El menú de Trilogy USA quedó casi entero en inglés: botones ([ Play Game ], [ Back ], [ Erase ]…), galerías, los 60 nombres de pistas de la banda sonora, zonas y jefes de MP1/MP2, ranuras, Traje Fusión, control parental |
| Trilogy (MP3) | los cuatro | 17 por idioma | 13 escaneos nuevos de Trilogy (terminales, ascensores, puertas, proyector), códigos de acceso, la pista de la galería y los avisos del tablón Wii y del control parental. El disco europeo los traduce en `RS5.PAK`; el USA no |

En Trilogy, el texto de MP3 ya es el revisado por Nintendo para Europa (comparte el 99,6 % de las
cadenas españolas con Trilogy PAL), así que casi ninguna errata de Corruption USA aparece allí.

Los nombres propios de zonas y jefes siguen el nombre oficial de cada idioma. Las frases están
redactadas para el port. Los discos europeos (RM3P01, R3MP01) solo se usaron para encontrar los
errores; no se copia su texto ni el runtime los lee.

## Cómo funciona

- **Hook.** Es el de los textos de gestos: `CStringTable::GetString` (0x803CDB38 en RM3E01;
  0x803CC1C8 en Trilogy MP3 y 0x8037E470 en el menú de Trilogy, trasladados por `make_title_tree.py`).
  Llama a `PrimeMotionTextOverride` (`runtime/src/hle/prime_motion_text.cpp`) con la dirección del texto
  UTF-8.
- **Correcciones.** Con un idioma distinto del inglés, `PrimeTextFixes::Apply`
  (`runtime/src/hle/prime_text_fixes.cpp`) busca el FNV-1a 64 del texto exacto, el idioma y el disco
  en `prime_text_fixes_table.inc`. Si está, aplica sus reglas de `prime_text_fixes_rules.inc`:
  - un fragmento y su corrección, solo en límites de palabra (para que "Bryo" no toque "Bryyo");
  - o la cadena entera.
- **Disco.** Cada entrada lleva los discos en que vale (1 Corruption, 2 Trilogy; casi todas, los dos).
  El runtime lee el código del juego que `system_bridge.cpp` deja en 0x80000000 (`RM3E` o `R3ME`).
  Sirve para los pocos textos que en un disco están mal y en el otro bien o mal de otra manera.
- **Copia.** La copia corregida se escribe en el bloque de 16 KiB bajo la FST (anillo de tamaño
  variable, como los textos de gestos) y el juego construye su cadena desde ahí.
- **Límite.** Se leen hasta 8 KiB por cadena; la más larga de los discos USA tiene 5,6 KB.
- **Gestos.** Los textos de gestos siguen funcionando igual en el modo teclado/ratón y de mando. Las
  dos tablas sí se solapan: desde la revisión del español (14/11), reglas como «en sentido
  antirreloj» también tocan avisos de gestos («Gira el mando en sentido antirreloj.»). Por eso el hook
  busca primero el aviso de gesto (por el hash del original) y solo aplica las correcciones si no lo es
  o si alguna acción del aviso no tiene tecla asignada. Los reemplazos en español de
  `prime_motion_text.cpp` ya usan la redacción revisada («en el sentido de las agujas del reloj»).

## Regenerar las tablas

Las dos `.inc` las genera `tools/prime_icons/text_fixes.py` a partir de
`tools/prime_icons/text_fixes_data.py`, que contiene las reglas:

- `FRAGMENTS`: fragmento → corrección, por idioma;
- `SCOPED`: lo mismo, limitado a una tabla o a una cadena (`ASSETID#índice`); con el prefijo `RM3E01:` o
  `R3ME01:` (también en `WHOLE`), solo en ese disco;
- `WHOLE`: cadena completa, identificada por `ASSETID#índice` y una guarda corta que debe aparecer en
  el original. La guarda evita tocar otra revisión del disco con otro texto en ese índice.

```
TEXT_FIX_ROOTS="<RM3E01 files>:<R3ME01 files>" python tools/prime_icons/text_fixes.py third_party/WiiCompiled/runtime/src/hle
```

- `<RM3E01 files>` es la extracción de investigación (`recomp/.tools/disc-extraction-rm3e01/files`).
- `<R3ME01 files>` es la de Trilogy USA (en Linux, `/mnt/mp3port/builds/disc-extraction-r3me01/files`,
  con `MP3/` y `fe/`).
- Se extrae de la imagen con una copia de `nod_extract_build_inputs` que acepte ese ID.
- Separador `:` en Linux y `;` en Windows.
- `TEXT_FIX_REPORT=<archivo>` escribe cada cambio con el texto antes y después, para revisarlo. Ese
  archivo contiene texto del juego: no publicarlo.
- El script se detiene si una regla global no encuentra nada, si un texto corregido supera 8 KiB o si
  una cadena recibe dos correcciones distintas en el mismo disco. Avisa ("also applied to an identical
  string left alone") si la misma cadena, en el mismo disco, queda corregida en un sitio y sin tocar en
  otro: el runtime reconoce el texto, no el sitio, así que la corrección llegaría a los dos. Las reglas del menú que ya estaban traducidas en un
  idioma salen como "not needed".

## Comprobado

- **C++ frente al generador.** Arnés que compila `prime_text_fixes.cpp` suelto y pasa las 28.589
  cadenas únicas de los dos discos (todos los idiomas) por `Apply`. En los cinco idiomas, 0
  diferencias con el resultado del generador; en inglés no cambia ninguna.
- **Verificación estructural de todas las traducciones de ambos discos** frente al inglés: iconos
  `&image`, balance de `&push`/`&pop`, `&if`/`&endif`, `&link`/`&endlink`, cadenas vacías y texto en
  otro idioma. Lo encontrado y corregible está en las reglas. Quedan, revisados y aceptados:
  - mismo botón con otra textura (B de menú en lugar de B del HUD);
  - frases reformuladas con un icono menos;
  - las opciones del menú de pausa en italiano, que usan otro estilo de casillas en sus cuatro cadenas.
- **Repeticiones QA** `hangar_spanish` (Linux, build `--qa`), sin errores:
  - en español, 59,93 FPS de media y ninguna ventana por debajo de 57;
  - en alemán (`'cfg:prime.language="german"'`, con comillas: sin ellas el TOML no es válido y el juego
    arranca en inglés), 59,19 y 59,23 FPS.

  En alemán una ventana marca 0 muestras (~1,7 s sin presentar al cargar `ScriptAchievement`). Pasa
  igual al arrancar en inglés, donde las correcciones no se activan: es la grabación española
  repetida en otro idioma, no este cambio.

  Esas grabaciones no pasan por los textos corregidos: la prueba en pantalla queda para una partida
  nueva.

## Revisión del español de Corruption (14 de noviembre de 2026)

El usuario notó frases mal adaptadas al jugar en español. Se leyeron los 3.349 pares inglés/español
distintos de Corruption USA y el usuario eligió qué corregir. La lista privada, con citas del juego, está
fuera del repositorio (`analysis/textos_es/revision_espanol_corruption.md`). Reglas en la sección
"Spanish review of 14/11/2026" de `text_fixes_data.py`:

- **Sentido cambiado u opuesto.** Pistas de jefes y escaneos que decían lo contrario (Omega Ridley, Cosechadora de
  Phazon, el aviso final sobre Samus Oscura, "Estación de Guardado" en lugar de Recarga), o diálogos que
  perdían el tono (Dane, el soldado del Olympus, el soldado cautivo).
- **Texto equivocado.** Escaneos con el texto de otro, fichas con otro título (Anhur, Gandrayda),
  estaciones de tránsito y números cambiados.
- **Nombres.** Se unifican con la revisión de Trilogy USA: Campo Aislante, Campeón poseído, Visor de
  Rayos X, Visor de Órdenes, Visor General, Omega Ridley, Estación de tirolina, etc. **El PED (Pila o
  Tanque de Phazon) se deja como está**, por decisión del usuario.
- **Adaptaciones** (proyecto "Dread", "Me encanta que los planes salgan bien", babor, timón...) y el
  inventario en segunda persona.
- **Erratas:** unas 150.

El 26/11 se añadió la bomba de palanca de Metroid3.pak: "Empuja repetidamente hacia atrás y hacia delante para bombear." pasa a "Tira del mando hacia atrás y luego empújalo hacia delante para bombear." (con Wiimote real; en teclado o mando se ve el aviso de gesto con la tecla). 1.116 cadenas, 882 reglas.

No se pudieron corregir cinco frases, porque su texto español es idéntico al de otra frase correcta y el
port las reconoce por el texto: el terminal de la bodega "Está desactivado" (uno está activo), los
datos del satélite "sobre Éter" (uno es de Tallon IV), el proyector "Se ve la imagen de Ghor" (uno no
recibe señal), "No se puede bombardear la zona…" (uno es "sin acceso") y "Desactiva el mecanismo de
seguridad" en un ascensor sin energía.

## Revisión del alemán, francés e italiano (2 de diciembre de 2026)

Pedida por el usuario para la 0.1.9. Método, sobre todas las cadenas de los dos discos:

- **Corrector ortográfico** Hunspell con los diccionarios de LibreOffice (de_DE, fr_FR, it_IT), buscando
  las palabras desconocidas que se parecen a otra palabra del juego.
- **Comparación palabra a palabra** con la revisión europea (RM3P01, R3MP01): solo para encontrar los
  cambios pequeños (erratas, concordancia), no se copia su texto.
- **Etiquetas de menú** (`&rollover`, `&link`, `&if`, `&lookup`) frente al inglés, quedándose con las que
  la revisión europea igualó al inglés.

Se corrigió (cifras aproximadas; reglas en la sección "German, French and Italian review" de
`text_fixes_data.py`; la lista privada de análisis está en `/mnt/mp3port/analysis/textos_idiomas/`):

- **Alemán (~110 reglas, sobre todo Corruption):** erratas (Anaylse, Millitär, Frieundes, Dronen,
  Störtechologie…), palabras que cambian el sentido ("Phazon-Versuchung" por *Verseuchung*, "Pfade der
  Leere" por *Lehre*, "Mecha-Ridley" por Meta-Ridley, Oamus I "achter" por séptimo emperador), el
  tratamiento de usted en mayúscula ("Vor Ihnen liegt") y unas 40 faltas de concordancia.
- **Francés (~60):** erratas y acentos (Uilisez, Vunérable, desactivé, réparatations…), concordancia
  (*pourraient*, *ennemies*, *portent*, *secourus*…) y Gandrayda como *chasseuse*.
- **Italiano (~30):** erratas (accessore→ascensore, emoraggia, riprisitinare…), "Sono le armi più
  pesanti" por *Solo*, "amministrare il vaccino" por *somministrare*, el Señor de la Ciencia de Bryyo en
  femenino en dos registros (masculino en todos los demás idiomas y en Trilogy) y el aviso del salto en
  Morfosfera, que lo llamaba "Salto Bomba" (el salto con bomba).
- **Menú de Trilogy, los cuatro idiomas (también español):** seis opciones iluminaban el resaltado de
  otra fila, las tres ranuras de amigos no iluminaban ninguno y el aviso de la lista de amigos decía
  NEGRO (es BLANCO) y "Metroid Prime 3" en lugar del juego que corresponde (`&lookup=gamename;`).
- **Español, Trilogy:** las reglas del 14/11 de las salas "North Jungle Court/Hall" se escribieron para
  Corruption, donde los dos nombres van una sala corridos; en Trilogy solo lo está el de Court. Ahora
  cada disco tiene las suyas.

Errores encontrados que no se pueden corregir con este sistema (el texto es idéntico a otro que está
bien, en el mismo disco):

- Corruption, alemán: el tercer botón de un selector de tres opciones (`FC36CD6C4FB05DE5` #3) repite el
  segundo, `choice=1` incluido.
- Corruption, español e italiano: una ventana emergente de dos opciones (`12805554C7EC2D1A`) usa la
  plantilla de otra (`73EC9E8F6F7D0005`).
- Trilogy: los botones Por defecto y Atrás (`FA53C4BF3E3641C6` #20, #21) no tienen resaltado, pero
  "Standard", "Zurück", "Atrás"… son también etiquetas normales en otros menús; el aviso de datos dañados
  `E92087CA58AB7B2C` #1 es el mismo texto que `F82D90109A7F1484` #1.

**Avisos de gestos.** Los 16 avisos están reconocidos en los cinco idiomas y en los dos discos
(comprobado contra las tablas: los 16 por idioma tienen hash). Se revisó la redacción de cada reemplazo
frente al original de su idioma; cambian tres del italiano (lanzar / tirar con el Fascio d'Aggancio, que
antes decían lo mismo, y "Punta verso lo schermo"). Los nombres de teclas y botones del aviso salen ahora
en el idioma del juego: botones del ratón, flechas y barra espaciadora (antes "Up", "L-Click" o "Clic
izq." según el idioma del sistema) y, con mando, los símbolos de PlayStation, la cruceta, las direcciones
de los sticks y su clic (antes "D-pad up", "RS stick up", "Cross" en todos los idiomas). En inglés no
cambia nada. Las letras y el resto de teclas siguen con el nombre de la distribución del teclado.

**Comprobado.** El arnés de C++ (`prime_text_fixes.cpp` suelto, con el disco y el idioma elegidos por
variable de entorno) da 0 diferencias con el generador en los dos discos y los cinco idiomas, salvo dos
cadenas que el generador corrige en un disco y el runtime, a propósito, en los dos ("Rotar sí", la misma
opción "Enable Pan" en Trilogy, y "Are you sure?", que en Corruption italiano también quedó en inglés).
En inglés no cambia ninguna. 1.362 cadenas y 1.104 reglas.

## No corregido (limitaciones)

- **Cadenas vacías.** En Trilogy, dos nombres de pistas del menú ("Emperor Ing Spider" y "Metroid
  Prime 2: Echoes Credits") están vacíos en los cuatro idiomas. Todas las cadenas vacías tienen el
  mismo hash, así que este sistema no puede distinguirlas.
- **Cuestionario de dificultad** en inglés de `NoARAM` (Trilogy, "Did you complete the battle in
  Tallon IV and Aether?"). También está en inglés en el disco europeo; parece un resto de la versión
  japonesa sin uso.
- **Textos de Metroid Prime 2 que sobran en `MiscData` de Corruption** ("Dark Beam", "Light World",
  "Chozo Battle Suit"…). No se usan.
- **Nombres de objetos en inglés en alemán** ("Morph Ball", "Screw Attack"): Nintendo los dejó así a
  propósito.
- **Estilo.** Revisiones de redacción que el disco europeo hizo sin que hubiera error (por ejemplo,
  imperativo frente a infinitivo en los objetivos).
- **Idioma de redacción.** Las traducciones nuevas en alemán, francés e italiano las ha escrito el
  port; conviene que alguien que hable cada idioma las vea en pantalla.
- **Cadenas idénticas en el mismo disco** con un uso correcto y otro roto: ver la revisión del 2/12.
- **Estilo del alemán, francés e italiano.** No se leyó todo el texto par a par como en el español del
  14/11; se buscaron erratas, concordancia y etiquetas rotas. Las diferencias de estilo con la versión
  europea (~1.000 a 1.400 cadenas por idioma en Corruption) se dejan.

## Dónde verlas en una partida nueva (español, Corruption)

- G.F.S. Olympus / Norion:
  - el soldado de la Federación tras cerrarse las compuertas ("Gracias por tu ayuda, Samus. Las
    compuertas blindadas se han cerrado…");
  - el escaneo de los escudos de enganche ("Escudo fijo").
- Pausa > Registro:
  - pasar el puntero por el marcador ("Cambiar marcador");
  - criaturas "Phaazoide carmesí" y "Soldado de phazita";
  - registros de misión de Cielolab/Bryyo ("DATOS:").
- Pausa > Opciones, en un deslizador: "Valores predeterminados".
- Menú principal > Extras:
  - "[ Galería de extras ]";
  - en la banda sonora, "Bloqueado", "Parar", "Oír" y "Ver".
- Log de un build QA: `[prime-text-fix] fnv=… text=…` por cada sustitución.

## Coste

Unos 98 KB en el ejecutable tras la revisión del español (1.115 cadenas, 881 reglas): 95 KB de tablas
y textos de las reglas y unos 3 KB de código. Antes de la revisión eran 62 KB (787 cadenas, 581 reglas).
Medido compilando el módulo con `-O3 -march=x86-64-v3` con las tablas y sin ellas.
