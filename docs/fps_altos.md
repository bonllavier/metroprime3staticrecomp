# Más de 60 FPS en el port de RM3E01

Petición del usuario (5 de noviembre de 2026): dar a quien tenga un PC mejor la posibilidad de superar los 60 FPS, sin dañar el juego ni RetroAchievements. El usuario no puede verlo en su monitor. La política de lógica a 60 Hz sigue en pie (`AGENTS.md`): nada de esto toca la lógica.


## V-Sync (`[video] vsync`, F1 > Video; 11 de noviembre de 2026)

Opción pedida por los usuarios. Está desactivada por defecto, que deja la presentación como estaba.

- **Off:** Aurora elige el modo.
  - Direct3D 12 en Windows y Vulkan en Linux con X11 + NVIDIA presentan con Immediate, que puede producir tearing.
  - Con la interpolación activa se usa Mailbox si la superficie lo ofrece: no bloquea y no produce tearing.
- **On:**
  - Con interpolación, Mailbox si existe.
  - En el resto de casos, Fifo: espera al refresco del monitor, sin tearing, con un refresco más de latencia aproximadamente.
  - Se aplica en el siguiente fotograma, sin reiniciar. F1 muestra el modo de presentación en uso.
- **Fifo con interpolación.**
  - `Present()` se bloquea hasta el refresco con el candado del dispositivo tomado, y la mitad de los fotogramas del juego pasan de su retrazado.
  - La interpolación baja entonces a una imagen por fotograma, es decir, 60.
  - Linux X11 + NVIDIA no ofrece Mailbox (solo Fifo, FifoRelaxed e Immediate), así que ahí V-Sync y más de 60 son incompatibles. F1 lo avisa en naranja.
- **Medido en Linux** (RTX 3050, monitor de 120 Hz, repetición `hangar_1x_window`):

  | Configuración | FPS medios |
  |---|---|
  | V-Sync off a 60 | 59,84 |
  | V-Sync on a 60 | 59,82 |
  | Interpolación a 120 sin V-Sync | 116,15 (Windows con la misma ruta: 116,0-116,7) |
  | Interpolación a 120 con V-Sync (Fifo), ventana | 59,87 |
  | Interpolación a 120 con V-Sync (Fifo), pantalla completa sin bordes | 59,59 |

- **Pendiente en Windows:** comprobar que D3D12 ofrece Mailbox con la interpolación activa (lo indica el registro "Surface offers present mode") y medir V-Sync a 60 y a 120.

## Qué se implementó

F1 > Video, «Frame rate above 60 (interpolated)», clave `[video] frame_interpolation_fps`:

| Valor | Opción | Comportamiento |
|---|---|---|
| 0 | Off | Igual que siempre; el valor por defecto |
| 1 | Match monitor | Tantas imágenes por segundo como el refresco del monitor |
| 120, 144, 165, 180, 240, 360 | Fijo | Esa tasa |
| 2 | Uncapped | Sube mientras el PC tenga margen, hasta 480 |

La lógica, el VI y la memoria del juego no cambian. Aurora vuelve a dibujar el fotograma ya grabado con las matrices interpoladas entre el fotograma anterior y el actual.

En un monitor de 60 Hz o menos la opción queda apagada sola y F1 lo avisa, porque esas imágenes se descartarían y los intentos cuestan fotogramas reales. Se comprueba cada segundo, por si la ventana cambia de monitor.

## Por qué interpolar y no acelerar la lógica

El bucle del juego ya es de paso fijo:

- `0x802EBAF4` acumula tiempo con `OSGetTime` y ejecuta ticks de `lbl_806795F8` segundos. **Siempre ejecuta al menos uno por llamada**, así que si el bucle corre más deprisa, el juego se acelera.
- `0x802EA018` elige ese paso en cada vuelta: 0,02 s (PAL) o 1/60 s, según `lbl_8067DF01`. El motor está parametrizado entre 50 y 60 Hz, no para 120.
- `30fps.txt` activa un modo propio del motor con dos ticks por dibujo (`gpMain+0x12D`). El caso contrario, dos dibujos por tick, no existe.
- El bucle dibuja justo después de actualizar, en el mismo hilo.

Subir el paso a 1/120 s con el VI a 120 Hz es técnicamente posible y lo descartamos:

- **Contadores por tick.** La auditoría del port de Prime 1 (`references/MetroidPrimePort/docs/HIGH_FPS_AUDIT.md`), de la misma familia de motor, encontró rozamientos aplicados por tick, tiempos de IA y temporizadores que cambian el juego. Allí se corrigieron en el código fuente; aquí serían unas 18.500 funciones traducidas más 74 RSO, sin fuente.
- **Literales de tasa.** Solo en el DOL hay 54 referencias a 60,0 (46 funciones) y 38 a 30,0 (34 funciones), y en los RSO 44 y 57 valores. Algunos serán grados y no fotogramas; hay que revisarlos uno a uno.
- **RetroAchievements.** `rc_client_do_frame` cuenta fotogramas: los contadores de impactos, los temporizadores y las tablas (`RC_FORMAT_FRAMES` asume 60 por segundo) dejarían de valer.
- **CPU.** Duplicaría el trabajo del hilo del juego, que ya es el límite en escenas pesadas. La interpolación solo gasta GPU y codificación.

El port de Prime 1 llega a la misma conclusión (`FRAME_INTERPOLATION.md`): deja la simulación a otra tasa como experimento y usa interpolación. Allí puede interpolar actores porque tiene el código fuente; aquí se hace en la capa gráfica, que es lo que ya hacía Aurora.

## RetroAchievements

No necesita ningún cambio. `PrimeAchievements::Frame()` corre en `AdvanceRetrace`, a 60 Hz, y la interpolación no escribe memoria del juego. Comprobado en replays: VI a 60,005 Hz con la opción activa. No se bloquea como el FOV porque no altera nada de lo que lee el servicio. Sigue pendiente la QA general de RetroAchievements (ver `retroachievements.md`), que no depende de esto.

## Qué estaba roto

La interpolación heredada existía, pero en Prime empeoraba el juego. Medido a 120 en el replay `hangar`: 60 imágenes por segundo y **30 fotogramas reales**. Las causas, en orden:

1. **Prime no daba calendario.** Presenta desde el propio retrazado (`VI_HLE_PresentFrame(..., false)`), camino que no pasaba horario a Aurora ni avisaba de fotogramas tardíos. El control adaptativo nunca actuaba y las imágenes salían en ráfaga. `StampInterpolationSchedule` da el mismo calendario a los dos caminos.
2. **El limitador de latencia bloqueaba cada imagen.** `dxgi_frame_latency.cpp` limita la cola a 1 fotograma y espera en cada `Present`, con el bloqueo del dispositivo de Dawn tomado. Con interpolación activa la cola sube a 4, el objeto solo se vacía y la superficie pasa a `Mailbox`, que muestra la imagen más nueva en cada refresco sin rasgado. Fuera de la interpolación todo sigue igual.
3. **Solo múltiplos de 60.** 144 Hz no se podía representar. Ahora cada tick del monitor cae en un punto del fotograma y se dibuja con ese peso (`policy::next_frame_cadence`). A 144 salen pesos como 0,42, 0,83 | 0,25, 0,67 | 0,08, 0,5, 0,92, con las imágenes espaciadas por igual.
4. **Latencia innecesaria.** La imagen real se mostraba un fotograma y medio después. El grupo arranca ahora en cuanto suele acabar la codificación, de modo que solo se retiene lo que exige la cadencia: como máximo 1 − 1/N de fotograma (8,3 ms a 120).
5. **Control adaptativo.** Decide por encima de `policy::next_images_per_frame`: baja si se pierde el 10 % de los fotogramas o la codificación llena el 80 % del periodo, y sube solo si la siguiente tasa cabe en el 60 %. Reintenta con espera doble tras cada fallo, hasta 256 s.
6. **Ubershader apagado con interpolación.** Los materiales en compilación desaparecían. Ahora se dibujan en su posición final en las imágenes intercaladas.

## Parpadeo y texturas que desaparecen (corregido el 7 de noviembre de 2026)

Primera prueba real del usuario, ya con un monitor de 120 Hz, y en el PC de un amigo: la imagen parpadeaba y a veces desaparecían texturas. Tres causas, de mayor a menor peso.

### 1. Cada lote mezclaba dos fotogramas del juego

Prime sella un lote (`aurora_end_frame`) en su retrazado VI o en el primer sondeo del juego tras la copia de pantalla (`present_on_copy`). Para entonces el consumidor GX ya ha grabado el principio del fotograma siguiente: el lote es «final del fotograma k + copia de pantalla + principio del fotograma k+1», con un corte que cambia en cada fotograma (ya visto en el SSAO, problema 14 de `ssao_aurora.md`). Medido en el replay `hangar`: **todos** los lotes, 36 dibujos de media tras la copia.

La interpolación volvía a dibujar el lote completo en cada imagen intercalada, antes que la real y sobre el mismo EFB. Al empezar la imagen real, el EFB ya no contenía el principio del fotograma k dibujado por la real anterior, sino el principio de k+1 dibujado por la intercalada. Resultado: la imagen real combinaba dos fotogramas (objetos que faltan o aparecen en otra posición, uniones con profundidad cruzada). La intercalada, a su vez, mezclaba la cabeza del fotograma sin interpolar con la cola interpolada. Además el emparejamiento era por lote, así que con el corte variable un mismo dibujo podía no encontrar pareja o encontrar la de otra instancia.

Corrección (`gfx/common.cpp`, `gx/frame_interpolation.cpp`, `aurora.cpp`):

- Con la interpolación activa, al sellar se cortan los pases posteriores a la última copia de pantalla (`startsGameFrame`) y se aplazan al lote siguiente, cuyas imágenes (intercaladas y real) los dibujan primero. Cada imagen dibuja así un fotograma del juego entero, de su inicio a su copia. Las imágenes intercaladas solo se repiten con interpolación si el lote empieza en un inicio de fotograma (`sealed_frame_starts_game_frame`); si no, se muestran copias de la real.
- Los datos de los pases aplazados siguen en la GPU: hay dos juegos de búferes (vértices, uniformes, índices, almacenamiento: 80 MB más, creados la primera vez que se aplaza) que se alternan en cada subida, y cada pase guarda el suyo (`RenderPass::bufferSet`).
- Emparejamiento y cadencia por fotograma del juego, no por lote: el límite es la copia de pantalla (`note_frame_interpolation_boundary`). La cabeza de un fotograma se empareja al sellar su lote y la cola al sellar el siguiente, contra el mismo fotograma anterior, y lo que reclamó la cabeza no lo vuelve a tomar la cola. Un sello sin copia de pantalla no inserta imágenes; dos seguidos (un título que presenta sin copias) vuelven al límite por sello.
- Un lote cortado por una lectura del EFB a RAM o por falta de espacio sigue siendo «no repetible»: no se aplaza nada y la imagen siguiente se duplica.

Prueba objetiva (`WII_COMPILED_QA_INTERP_WEIGHT_ONE` + `WII_COMPILED_QA_INTERP_COMPARE_EVERY=15`): con peso 1 la imagen intercalada debe ser idéntica a la real. Código nuevo: **694 de 694 grupos idénticos píxel a píxel**. Comportamiento anterior (`WII_COMPILED_QA_INTERP_NO_CARRY`): 385 de 699, con hasta el 48 % de la imagen claramente distinta y 73 grupos por encima del 1 %.

### 2. Sin SSAO ni efectos de escena en las imágenes intercaladas

El SSAO (activado por defecto), los reflejos del suelo y los rayos de luz se aplicaban solo en la imagen real. A 120 Hz se alternaban imágenes con y sin ellos: parpadeo. Ahora, con fotogramas completos, cada imagen intercalada los calcula también; la lectura de colores de zona sigue siendo una por fotograma. Coste: el doble de SSAO; con la presentación simulada el `hangar` mantiene 119,5 imágenes/s.

### 3. Texturas recién cargadas sin decodificar

Las imágenes intercaladas se codifican antes que la real y no ejecutaban las decodificaciones CMPR ni las conversiones de paleta, que solo hacía la real: una textura cargada en ese fotograma salía vacía o antigua en la intercalada. Ahora la primera imagen del grupo decodifica, y las conversiones de paleta corren en todas (su origen puede ser una copia del EFB de esa misma imagen).

### Cortes de cámara

Interpolar entre dos planos distintos inventaba un plano intermedio. Para cada dibujo estático emparejado, `actual · anterior⁻¹` es el movimiento de la cámara; si al menos el 40 % de 16 o más pares saltan más de 35° o 5 m en 1/60 s, ese fotograma se muestra sin intercaladas. En 4 minutos de `hangar`: 7 cortes (cargas y transiciones), ninguno en juego normal.

### El limitador de FPS del driver (causa en el PC del usuario)

En el PC del usuario la opción nunca podía pasar de 60: el perfil global del driver de NVIDIA tiene **«Velocidad máxima de fotogramas» = 60** (ajuste de usuario) y «Modo de baja latencia» activado. El driver duerme dentro de `Present` para cumplirlo: ~10 ms por llamada con la GPU al 14 %, y como `Present` retiene el bloqueo del dispositivo de Dawn, frenaba la codificación y el control adaptativo bajaba a una imagen por fotograma. Era la «espera dentro de `Present`» que se atribuyó a un V-Sync forzado; la fase variaba despacio porque es un limitador, no la sincronía con el monitor. Con la presentación simulada el mismo PC da 119,5 imágenes/s.

- Al arrancar, `dxgi_frame_latency.cpp` lee (solo lectura, NvAPI DRS) el límite del perfil del ejecutable o, si no tiene, del global: `[frame-limit]` en el log.
- Un límite de 61 o menos deja la opción apagada, como un monitor de 60 Hz, y F1 > Video explica dónde cambiarlo. Uno mayor acota el objetivo.
- `recomp/tools/nvidia_game_profile.py check|create|delete` crea o quita un perfil de NVIDIA solo para los ejecutables del port con el limitador desactivado. No se ejecutó `create`: cambia la configuración del driver y lo decide el usuario.

### Modo de baja latencia (opcional)

F1 > Video, «Low latency (predicted in-between images)», clave `[video] frame_interpolation_low_latency` (apagada por defecto). La interpolación muestra primero la imagen intermedia entre k-1 y k, así que la real k llega medio fotograma después (8,3 ms a 120) más lo que tarda en codificarse la intermedia. En baja latencia la real k sale en cuanto se codifica y las imágenes siguientes la prolongan con su último movimiento (pesos 1 + w: 1,5 a 120). Cuando el movimiento para o cambia de sentido, la imagen predicha se pasa medio fotograma; por eso solo se extrapola si el par se mueve como mucho 30° y 30 unidades por fotograma, y si no se muestra el propio fotograma.

- `aurora.cpp`: con la opción, la real se codifica primero (sin finalizar los pases), se entrega al presentador al momento y luego se codifican las predichas, con `presentAt` = entrega de la real + (w − 1) periodos. La instantánea de profundidad para `GXPeekZ` es siempre la de la imagen real.
- Prueba de equivalencia con peso 1 en este orden: 681 de 681 grupos idénticos. Presentación simulada: 119,3 imágenes/s. Test `LowLatencyPredictsPastTheFrameOnlyForSmallMotion`.

## Juntas abiertas, líneas blancas y fuego clonado (corregido el 7 de noviembre de 2026)

Con 120 FPS ya en pantalla, el usuario vio líneas blancas parpadeantes en los bordes de las paredes (sobre todo al disparar) y el fuego de los candelabros de Bryyo duplicado en otro sitio. A 60 no pasaba. Las capturas F5 guardan la imagen real, que salía bien; el fallo estaba en las intercaladas. Tres causas, en `gx/frame_interpolation.cpp`:

1. **Emparejamiento sin límite de distancia.** El fuego y las chispas son sprites con matriz propia que nacen y mueren cada fotograma (en una captura, 9 sprites en un fotograma y 19 en el siguiente, con el mismo material). El sobrante se emparejaba con otro sprite a decenas de metros (la puerta admitía 1500 unidades) y la intercalada lo dibujaba a medio camino: el clon. Ahora `within_reach` exige que un dibujo de una matriz esté a menos de 2,5 m (`kMaximumObjectStep`) de su pareja según una de tres referencias: donde estaba en pantalla (pegado a la cámara), donde lo lleva el movimiento de la cámara (estático en el mundo) o donde lo lleva su propio último movimiento. El movimiento de la cámara se calcula por votación (`estimate_camera_delta`) entre los dibujos cuya identidad exacta aparece una sola vez en los dos fotogramas. Si no hay pareja dentro del límite, el dibujo se muestra donde está.
2. **Cada pieza giraba alrededor de su propio origen.** La interpolación descomponía cada matriz y movía su origen en línea recta mientras la cámara giraba, con un error distinto según el origen de cada pieza: dos piezas vecinas dejaban una rendija. Ahora, si `delta = actual × inversa(anterior)` es rígido, el par sigue el movimiento helicoidal de `delta` (`prepare_screw`/`evaluate_screw`), que depende solo de `delta`. Todas las piezas estáticas comparten el `delta` de la cámara y caen en el mismo sitio. Si cambia la escala, se usa la descomposición de antes. En baja latencia, la decisión de extrapolar también depende de `delta`, así que es la misma para toda la escena, y un dibujo con huesos (paleta) se extrapola entero o nada.
3. **Piezas sin pareja paradas.** La luz del disparo cambia el material de algunas piezas de pared, que perdían su identidad y se quedaban en su posición final mientras el resto se movía. Ahora hay una tercera identidad, solo geometría y topología de matrices (`FrameInterpolationDrawIdentity::geometry`), y un dibujo que sigue sin pareja toma la de un dibujo emparejado con exactamente la misma matriz (`borrowedPrevious`, sin reclamar la pareja ni sembrar predicción). Por eso se preparan copias de uniformes para todos los dibujos de un marco con predecesor.

Tests: `SpriteWithoutANearbyPartnerIsNotDrawnHalfwayToAnother`, `DrawWithoutPartnerMovesWithItsSameMatrixSibling`, `CameraTurnKeepsPiecesWithDifferentOriginsTogether` (falla con la descomposición: la esquina común de dos piezas a 30 m con giro de 12° no coincide). El usuario confirmó que los gráficos quedaron bien. Diagnóstico QA: `borrowed=` y `camera_estimates=` en `[prime-interp]`.

## Salas a 60 y salas a 120: el control del ritmo culpaba a las imágenes (corregido el 7 de noviembre de 2026)

El control baja las imágenes intercaladas cuando en una ventana de 60 fotogramas el 10 % o más llegan tarde (más de 25 ms entre sellados), y cada bajada doblaba la espera antes de volver a subir, hasta 256 ventanas (unos 4 minutos). En la grabación F8 del usuario (i7-4790), los fotogramas tardíos son los pesados del propio juego: en ellos la lógica (`func_801AF4B4`, `func_800E1298`) y la expansión de listas de visualización del consumidor GX duplican su peso, mientras que el trabajo de interpolación va en otros hilos. El hilo del juego espera al retrazado el 14,5 % del tiempo a 60 y el 15,6 % a 120, así que las imágenes no lo frenan. A 60 seguía habiendo unos 20 fotogramas tardíos cada 5 s en las salas pesadas. La carga de codificación era 0,30-0,40.

`policy::step_images_per_frame` (`render_policy.hpp`): una bajada causada solo por fotogramas tardíos es una prueba. Si en la ventana siguiente, ya sin imágenes, siguen llegando tarde al menos la mitad, se vuelve al ritmo anterior y durante 60 ventanas los fotogramas tardíos no cuentan. Si dejaron de llegar tarde, las imágenes eran la causa y se mantiene la bajada con la espera doblada (ahora como mucho 32 ventanas). Las bajadas por carga de codificación o presentación no cambian. Cada fotograma tardío sigue saliendo sin sus intercaladas. Tests `RenderPolicyImageRate.*`; `probe_restores=` en `[prime-interp]` cuenta las pruebas deshechas.

El usuario confirmó que los 120 FPS quedaron más estables. Los fotogramas tardíos del propio juego son coste de CPU de la lógica en ese procesador, un problema distinto de la interpolación.

## Mapa del menú de pausa a 30 FPS: emparejamiento cuadrático (corregido el 7 de noviembre de 2026)

Con la interpolación activada, el mapa del menú de pausa bajaba a unos 30 FPS. Con 60 FPS, o en otras pantallas del menú, no pasaba. En la grabación F8 del usuario (`stack_profile_20261107_214703.txt`), `[prime-interp]` daba `candidates=4947` y `presents_per_s` 20-35. `[frame-worker-slow] phase=seal_encode` tardaba 30-76 ms por fotograma. En esos segundos, el 61 % de las muestras del hilo de fotogramas estaba en el emparejamiento (`process_segment`: `transform_match_distance_squared`, `within_reach` y la ordenación de aristas). En segundos normales era menos del 1 %.

El mapa dibuja miles de piezas con la misma malla y el mismo material, y el emparejamiento comparaba cada una con todas. La rejilla de celdas de 1500 unidades metía todo el mapa en una celda. Además, el tope de 65 536 aristas solo contaba los pares aceptados. Con piezas separadas, la puerta de 2,5 m rechazaba casi todos los pares y el recorrido llegaba a N² completo. En la prueba con 3150 piezas costaba 143 ms por fotograma con piezas separadas y 17 ms con piezas juntas.

Cambios en `frame_interpolation.cpp`:

- Las piezas que conservan su matriz se emparejan primero por hash del valor exacto (distancia cero, el par que el voraz elegiría igual).
- La rejilla usa celdas de 2 × 2,5 m × 1,01. Cada entrada anterior se archiva bajo sus tres referencias de alcance: posición, predicción y movimiento de cámara. Son las de `reach_references`, que comparte con `within_reach`. Cada dibujo consulta solo el bloque de 2 × 2 × 2 celdas más cercano. Es una lista plana ordenada, sin asignaciones por celda, y no oculta ningún par que la puerta aceptaría.
- El trabajo se cuenta antes de hacerlo: 16 384 + 8 por dibujo. Si se supera, como con piezas apiñadas dentro del alcance unas de otras, se recurre al emparejamiento por orden de envío. El mismo fallback ya existía al desbordar, pero antes llegaba después de evaluar 65 536 pares en cada pasada.

Resultado en `FrameInterpolationContract.ThousandsOfLookalikeDrawsMatchCheaplyAndToThemselves`: 0 pares evaluados con las piezas juntas y 14 256 (unos 4,5 por pieza) con las piezas separadas, frente a unos 10 millones antes. Cada pieza sigue emparejada consigo misma mientras el mapa se desplaza. El tiempo restante, 5-10 ms en la prueba, es el coste fijo por dibujo, el mismo que con identidades únicas. `frame_interpolation_pair_evaluations()` expone el contador para las pruebas.

Segunda grabación (`stack_profile_20261107_222355.txt`): el bajón a 30 desapareció. Con el mapa alejado o en perspectiva quedaba a 60. Con dos imágenes, la carga de codificación era 0,53 y había 10/60 fotogramas tardíos. La prueba de ritmo bajó a una imagen y la mantuvo. Con una imagen la carga era 0,29, y para subir hace falta que 0,29 × 2 < 0,5, así que no volvía a subir. El emparejamiento seguía siendo un 19 % del hilo de fotogramas. Venía de muchos grupos medianos apiñados por la vía de todos los pares (≤ 1024 pares por grupo).

Cambios:

- El emparejamiento por matriz idéntica se aplica a todos los grupos de una matriz, no solo a los grandes, así que un mapa quieto se empareja en tiempo lineal.
- Hay un presupuesto de pares para todo el segmento, con la misma fórmula (16 384 + 8 por dibujo). Un grupo que ya no cabe se empareja por orden de envío.
- `transform_match_distance_squared` calcula en float. Cualquier valor no finito o desbordado deja la suma no finita.

En la prueba, con grupos de 30 piezas apiñadas desplazándose, se miden 41 400 pares por fotograma, el tope, frente a unos 94 500 sin presupuesto.

Tercera grabación (`stack_profile_20261107_224327.txt`): el mapa alcanza 120 a ratos y vuelve a 60. Con dos imágenes, el hilo de fotogramas estaba ocupado ~79 %. Codificar en Dawn era ~40 %, la preparación por dibujo ~28 % y el emparejamiento seguía siendo ~20 % con una imagen. Había 6-7/60 fotogramas tardíos, justo el umbral del 10 %. La prueba bajaba a una imagen, dejaban de llegar tarde y se mantenía la bajada con espera doblada.

Cambios:

- El presupuesto de pares baja a 4096 + 4 por dibujo.
- Al agotar el presupuesto, cada pasada empareja por orden de envío dentro de su propia identidad. Antes solo lo hacía la pasada estable, que mezcla mallas distintas con el mismo material.
- Las referencias de alcance de cada entrada anterior se calculan una vez por segmento, no una vez por par.
- Los vectores de pares preparados (megabytes con 5000 dibujos) se conservan entre segmentos en vez de asignarse en cada fotograma.

En la prueba de grupos de 30 piezas apiñadas se miden 16 660 pares por fotograma, frente a 41 400.

La política (umbral del 10 %) no se ha tocado: esos fotogramas tardíos son tirones reales.

Cuarta grabación (`stack_profile_20261107_225604.txt`): el mapa ya no baja de ~100 y casi todo el tiempo está con dos imágenes (101-121 por segundo, ~1 fotograma tardío por segundo). El hilo de fotogramas estaba ocupado ~94 %:

- codificación Dawn y driver ~55 %: 5000 dibujos × 2 imágenes;
- preparación de interpolación ~28 %.

Medido por fases en la prueba (3150 dibujos): emparejamiento 0,8-2,3 ms, preparación de pares 1,1 ms, detección de corte 0,25 ms e interpolación en el pool 0,3 ms.

Cambios:

- La preparación de pares de una matriz (`prepare_affine_pair`, posición y normal) se reserva en el bucle serie y se rellena en el `InterpolationWorkerPool`.
- `MatchEdge` pasa a 12 bytes y se ordena por los bits de la distancia (finita y no negativa, monótona como entero).
- La detección de corte usa una muestra de 256 pares repartidos.
- En las pasadas posteriores se comprueba primero si quedan dibujos sin pareja antes de buscar el grupo.
- La comprobación de matrices idénticas se hace primero en orden de envío con `memcmp`. El hash solo se usa si algo estaba quieto o el grupo es diminuto.
- Antes de construir la rejilla se estiman los pares por la extensión del grupo, como si estuviera repartido uniformemente: agrupado solo añade pares. Si la estimación supera 4× el presupuesto, el grupo pasa directamente a orden de envío.
- La rejilla busca celdas en un `absl::flat_hash_map` de rangos en vez de con búsqueda binaria.
- `pipeline_cache.cpp`: cada hilo recuerda las pipelines que ya encontró listas (manejadores crudos y generación que se incrementa con `g_pipelines.clear()`, la única operación que quita entradas). Así `bind_pipeline` ya no toma `g_pipelineMutex` en cada cambio de pipeline.

Prueba de mapa, mediana por fotograma (con el juego abierto, medidas ruidosas):

| Caso | Antes | Ahora |
|---|---|---|
| Juntas | ~3,0 ms | ~2,2 ms |
| Grupos de 30 | ~3,2 ms | ~2,5 ms |
| Separadas | ~4,0 ms | ~3,3 ms |

De lo que queda en el hilo de fotogramas, parte se ejecuta ahora en el pool.

Si el hilo sigue saturado, lo único grande que queda es la codificación Dawn (dos imágenes de ~5000 dibujos). Reducirla exigiría solapar la codificación de la imagen nativa con la preparación de la intercalada, que hoy debe terminar antes de desmapear el staging en `end_batch_impl`.

Quinta grabación (`stack_profile_20261107_231553.txt`, mapa de otra zona): el usuario nota que se mantiene más cerca de 120, pero un tramo de ~30 s cayó a 60.

La causa fue la política, no la carga:

- La bajada empezó en una ventana de transición (206-344 dibujos) con 6/60 fotogramas tardíos del propio juego. La prueba bajó a una imagen, los tardíos cesaron y se mantuvo.
- Ya en el mapa, con una imagen la carga era 0,29. El crecimiento pedía 0,29 × 2 < 0,50, así que no volvía a subir aunque el hilo de fotogramas estaba ocioso el 63 %. Con dos imágenes, ese mapa mide 0,43-0,59.

`next_images_per_frame`: el paso de la imagen nativa a la primera intercalada usa un margen de 0,65 (`kRoomToGrowFromNative`), todavía por debajo del umbral de sobrecarga de 0,70. Los pasos siguientes mantienen 0,50 con la predicción lineal. Tests en `ControllerClimbsOnlyWhenTheNextRateFits`.

Tras la grabación, en el mapa de 3716 dibujos hubo una bajada por carga (encode 0,72 con dos imágenes, 11/60 tardíos). No quedó en ningún F8; pendiente de otra grabación si se repite.

## Cuelgue corregido: inversión de bloqueos en `efb_ram`

Afecta también a quien juega sin interpolación, aunque con mucha menos probabilidad. Dos hilos:

- El presentador, dentro de `Present` y con el bloqueo del dispositivo de Dawn, recibe el aviso de un `MapAsync` terminado. `complete_async_slot` quiere `g_asyncMutex`.
- El hilo de sellado tiene `g_asyncMutex` en `seal_async_downloads` o `encode_async_downloads` y llama a Dawn (`CreateTexture`, `CreateBuffer`, comandos), que quiere el bloqueo del dispositivo.

Resultado: congelación permanente, con el VI y el audio vivos. Se reprodujo en el replay real a 120. La regla es que **no se llama a Dawn con `g_asyncMutex` tomado**, ni se destruye un búfer con él: `AsyncState::Encoding` reserva el slot mientras el mutex está suelto. `depth_peek` y `post_process` ya cumplían la regla.

Pista para futuras capturas: `capture_prime_hang.py` con el presentador dentro de `webgpu_dawn.dll` en una espera de mutex, con un símbolo `CallbackHelper<WGPUBufferMapCal...` en la pila, y el hilo de sellado también en Dawn.

## Imágenes sincronizadas con el refresco del monitor (8 de noviembre de 2026)

El usuario notaba que, a 120 en un monitor de 120 Hz, la imagen a veces no se sentía fluida aunque el contador marcara 120, y la mayor parte del tiempo sí. Preguntó por el V-Sync.

**Causa.** Con interpolación, la superficie está en `Mailbox`: en cada refresco el monitor muestra la imagen terminada más reciente, sin rasgado y sin bloquear al juego (el V-Sync clásico, `Fifo`, bloqueaba el hilo que codifica y por él al juego). El presentador entregaba cada imagen según el reloj del juego (rejilla VI de 16,666 ms) o, en baja latencia, en cuanto terminaba de codificarse, con unos 2 ms de variación. Cuando esas entregas caían cerca del instante de un refresco, un milisegundo decidía en cuál entraban: dos en el mismo (la primera nunca se ve) y ninguna en el siguiente (la anterior se ve dos veces). La fase entre los dos relojes cambia despacio, de ahí los ratos buenos y malos.

**Medición objetiva.** Interruptor privado `WII_COMPILED_QA_DISPLAY_CADENCE=1` (`dxgi_frame_latency.cpp`): un hilo lee cada ~1,5 ms `GetFrameStatistics` de DXGI (qué `Present` está en pantalla y desde qué refresco) con una referencia propia de la cadena de intercambio. Como cada imagen visible dura al menos un refresco, se ve cada una: `[display-cadence]` cada 10 s cuenta imágenes mostradas, pasos limpios (una nueva por refresco), refrescos repetidos e imágenes perdidas. Una primera versión leía justo después de cada `Present` y, con la sincronía, coincidía con el instante en que DXGI actualiza: inventaba parejas de pérdida y repetición. Funciona en ventana sin bordes con el modelo flip de Dawn en Windows 10.

**Qué se hizo.**

- `display_refresh.cpp` (Aurora, Windows): un hilo espera los blancos verticales del monitor de la ventana (`IDXGIOutput::WaitForVBlank`, salida localizada con `MonitorFromWindow`) solo mientras la interpolación y la opción están activas. `policy::observe_refresh` (`render_policy.hpp`) ajusta con un lazo de segundo orden la fase y el periodo, descarta despertares tardíos y exige 120 refrescos regulares, poco jitter y un periodo a menos del 1 % del modo de pantalla. En el PC del usuario fija entre 119,977 y 120,005 Hz con 13-55 µs de jitter según la sesión.
- Refresco variable (G-Sync/FreeSync): los refrescos siguen a las entregas y alinear se perseguiría a sí mismo. Si la regularidad se pierde mientras se usa, se espera 2 s, 8 s y 32 s antes de reintentar y a la cuarta se deja apagado en ese monitor (`[refresh-sync]` en el log).
- `encode_sealed_frame` da a cada imagen un tiempo estable `alignAt`: la frontera VI de su fotograma más un desfase que sigue el lado tardío de cuándo están listas (sube en pocos fotogramas, baja despacio); las intercaladas, (w − 1) o (w − sesgo) periodos después. Una imagen tardía sale tarde en su propio refresco en vez de desplazar a todas las siguientes. Con la media en lugar del lado tardío, la mitad llegaban tarde en las salas pesadas.
- El presentador (`align_to_display`) lleva ese tiempo a la rejilla del monitor con `policy::align_to_refresh`: cada imagen sale al 20 % de su intervalo, un refresco después de la anterior. El desfase medio se mantiene entre −0,2 y 1,05 periodos con histéresis; cuando la diferencia de relojes lo saca del margen se mueve un refresco (una repetición o una imagen compartida, inevitable). Nunca se retiene una imagen más de dos refrescos. Solo si las imágenes van como mucho al ritmo del refresco (paso ≥ 0,95 periodos); también con una imagen por fotograma, para que cada una ocupe dos refrescos exactos.
- **Solo con margen** (`policy::step_align_gate`, `frame_interpolation_has_headroom`): se alinea tras dos ventanas de ritmo tranquilas (tasa al máximo, como mucho 2 de 60 fotogramas tarde, carga de codificación < 0,6). Si se pierde mientras se alinea, la siguiente apertura espera el doble (hasta 32 ventanas); un minuto sin problemas lo perdona. Además, `policy::note_alignment_lateness` la aparta mientras más del 10 % de las imágenes llegan tarde a su refresco y vuelve tras dos ventanas tranquilas. Motivo, medido: en baja latencia, una imagen retenida para su refresco conserva su búfer de la cadena de intercambio y deja la cola de la GPU detrás de su `Present` (D3D12 voltea después de todo lo enviado antes); en las salas pesadas el juego llegaba tarde mucho más a menudo y el control de ritmo se quedaba en una imagen por fotograma.
- F1 > Video, «Sync images to the monitor's refresh», clave `[video] frame_interpolation_display_sync` (activada por defecto, solo actúa con la interpolación encendida). F1 dice a qué frecuencia está sincronizado, si está en pausa por falta de margen o por qué no se sincroniza. Coste: unos 4 ms de latencia media mientras alinea.

**Parámetros.** Elegidos en una simulación (`RenderPolicyRefreshAlignment.*`): 120 imágenes/s contra 119,98 Hz durante 200 s, imágenes listas ±2 ms alrededor de su tiempo estable y una GPU que tarda hasta 3 ms. Sin alinear salen ~3.900 repeticiones y pérdidas; alineado, las ~4 que obliga la diferencia de relojes. La fase 0,35 dio lo mismo que 0,2 en el juego. Interruptores privados: `WII_COMPILED_QA_ALIGN_PHASE`, `_EARLIEST`, `_LATEST`; `WII_COMPILED_QA_NO_DISPLAY_SYNC=1` vuelve a la entrega sin alinear. `[refresh-align]` cada 10 s cuenta imágenes a tiempo y tardías y el desfase medio.

**Resultados en el PC del usuario** (i7-4790, RTX 3050, monitor de 120 Hz, ventana sin bordes; replays `hangar_i120_lowlat` y `hangar_i120`, lector exacto). Las vueltas varían mucho de una a otra en este PC (VS Code cargaba la CPU en segundo plano), así que solo se comparan corridas alternas en las mismas condiciones.

| Prueba | Sin sincronía | Con sincronía |
|---|---|---|
| Tramo tranquilo (80 s), baja latencia, tres pares alternos: refrescos limpios | 85,9 / **44,0** / 98,0 % | 99,2 / 85,8 / 83,2 % |
| Ventanas de 10 s con la alineación activa | — | 98 a 99,9 % limpias |
| Vuelta completa, baja latencia, con la puerta de margen: FPS medios | 103,1 | 103,2 |
| Ventanas a una imagen por fotograma en esa vuelta | 7 de 86 | 7 de 86 |

- Sin sincronía, la calidad depende de la fase entre los dos relojes en cada sesión: de 44 % a 98 % de refrescos limpios en el mismo tramo. Es el «a veces fluido y a veces no» del usuario.
- Con la alineación activa, las ventanas de 10 s salen limpias al 98-99,9 %. Las peores corridas «con» son ventanas en que la puerta de margen la tenía cerrada (el PC iba cargado) y se volvió a la entrega de antes.
- Antes de la puerta, alinear siempre en baja latencia empeoraba las salas pesadas (83-100 FPS frente a 103, 43 de 84 ventanas a una imagen por fotograma). Con ella, esas salas quedan como sin sincronía.
- Tras el arreglo de `efb_ram` (abajo), las 12 vueltas completas a 120 reales terminaron; antes se colgaban 6 de 7.

**Cuelgues encontrados por el camino.** Las pruebas a 120 reales se colgaban a menudo antes de terminar el recorrido, con y sin la sincronía. Las capturas (`capture_prime_hang.py`) señalaron la lectura asíncrona de copias EFB a RAM (`efb_ram_copy.cpp`): corregido, ver «Cuelgue 2» en `iluminacion_motor.md`. Después, todas las vueltas completas terminaron. Aparte queda una desincronización del replay `hangar_i120*` hacia el fotograma 15.000 (`Unsupported /dev/stm/immediate ioctl=0x3002` y una escritura MMIO bloqueada en `0xcd000004`), que ya aparecía el 5 de noviembre y no volvió a salir tras el arreglo.

## Huecos negros en Samus durante cinemáticas con baja latencia (corregido el 10 de noviembre de 2026)

El usuario vio parpadeos y huecos negros en la geometría de Samus (Zero Suit y con traje) en las cinemáticas del principio, solo a 120 con interpolación y nunca a 60. Las ráfagas F5 no lo muestran: guardan la imagen real, no las intercaladas. En esas tomas Samus es un modelo con paleta de huesos (hasta 10 matrices por dibujo) partido en varios dibujos que comparten huesos, y el usuario juega en baja latencia (las intercaladas se extrapolan medio fotograma más allá del real).

Dos fallos en `gx/frame_interpolation.cpp`:

1. **Sin freno de rotación para los huesos.** `prepare_indexed_pair` solo medía la traslación; `rotationDot` quedaba en 1, así que `extrapolation_allowed` dejaba predecir cualquier hueso aunque girara 90° por fotograma. En un parpadeo o en las piezas del traje encajando, la pose predicha se pasaba de largo. Ahora mide el giro por los tres ejes de la matriz (el mismo umbral de 30° por fotograma que las piezas rígidas) y no predice si la longitud de un eje cambia más de un 20-25 %.
2. **Decisiones por dibujo, no por esqueleto.** Si una pieza no tenía pareja válida se mostraba en su pose real mientras la vecina se interpolaba, y en baja latencia una pieza podía extrapolarse y la vecina no: la malla se abría por la costura. Ahora los dibujos cuyas paletas comparten un hueso idéntico byte a byte forman un esqueleto (unión-búsqueda sobre las mismas claves que ya emparejaban los huesos) y toman una sola decisión: si una pieza no se puede interpolar, todo el esqueleto muestra el fotograma real en esa imagen; si un hueso no se puede predecir, ninguna pieza se extrapola.

El coste es que, en esas imágenes concretas, el personaje se ve a 60 en vez de partirse. Tests `LowLatencyDoesNotCarryAFastTurningBonePastTheFrame` y `PiecesOfOneSkeletonTakeTheSameDecision`; los dos fallan con el código anterior (el hueso rápido se extrapolaba y la pieza vecina se movía mientras la otra se quedaba quieta).

Sin comprobar en el juego: no hay grabación QA de la partida nueva con esas cinemáticas. Pendiente de que el usuario las vea de nuevo a 120 con baja latencia.

## Pantallas verdes de la nave que parpadean al girar (corregido el 10 de noviembre de 2026)

En la cabina de la nave de Samus, las pantallas verdes de la consola parpadeaban al girar la cámara a 120; a 60 no. Las ráfagas F5 (`capture_20261110_0449*`) muestran solo la imagen real, pero sus listas de dibujos lo explican: en los dibujos de la consola con mapa de entorno o proyectado (`ppl=1 metal=1`, texgen desde la normal) la matriz de textura `tm2` lleva la rotación de la cámara (`1,-0.00087…` en un fotograma, `0.99932,-0.0369…` en el siguiente, unos 2° de giro). La interpolación movía la geometría a medio camino pero dejaba las matrices de textura del fotograma actual, así que en cada imagen intercalada la capa brillante de las pantallas iba medio fotograma por delante del panel y volvía: parpadeo. Los bucles de animación de las pantallas (capas aditivas cuyo color konst late 0,70 → 0,55 → 0,40 → 0,25 por fotograma, y desplazamientos lentos de UV) no lo causan.

Corrección: `shader_info.cpp` anota dónde están en el bloque de uniformes las matrices de textura que el dibujo usa (las de la región de posición con ranura ≥ 10 y las post-transform usadas), `record_interpolation_draw` guarda su valor en el fotograma (`InterpolationFrame::textureMatrices`) y al rellenar cada imagen intercalada se interpolan con el mismo peso que la geometría si el paso fue suave (`texture_matrix_moves_smoothly`: giro de hasta 0,2 por coeficiente con su desplazamiento, o un desplazamiento puro de hasta 0,02, un desplazamiento lento). Un salto (una animación que cambia de celda, un giro muy rápido) conserva el valor del fotograma. Se aplican después de la geometría y solo si esta se movió: un esqueleto o una pieza que no se predice en baja latencia deja también sus mapas en el fotograma. Test `TextureMatricesMoveWithTheCameraButNotAcrossJumps`.

Mejora de paso: los reflejos de entorno de todas las superficies metálicas (cabina, armadura) acompañan ya al giro en las imágenes intercaladas. El parpadeo que el usuario seguía viendo en la nave tenía otra causa (sección siguiente).

## Pantallas verdes de la nave que se oscurecen al girar (corregido el 12 de noviembre de 2026)

Síntoma: con la interpolación a 120, al girar la cámara de un lado a otro dentro de la nave, los paneles verdes de la consola parpadeaban; a 60 o con la cámara quieta, no. Igual en Windows y en Linux: el código es común.

Cómo se encontró: F5 y F11 solo guardan imágenes reales, así que se añadió **F4** (build de prueba, ver la tabla de abajo), que guarda también las intercaladas. Las capturas mostraron que, cada 6 a 8 fotogramas, la imagen intercalada sacaba las pantallas de la consola derecha casi negras (la base del panel en su sitio, sin el contenido brillante), mientras que las reales de antes y de después estaban bien. Ese ritmo coincidía con el cambio de imagen de las pantallas: el contenido pasa por cuatro estados de animación, uno cada 7 fotogramas. El registro de emparejamiento de la misma captura dio la causa. Cada estado es un dibujo con paleta de matrices (`PNMTXIDX`) distinto, y en el primer fotograma de un estado aparece un dibujo que no estaba en el anterior: los cuatro identificadores nuevos volvían cada 28 fotogramas, justo donde las pantallas se oscurecían.

Causa: ese dibujo no tenía pareja ni ninguna ranura de su paleta con el mismo hueso en un dibujo emparejado, así que la paleta quedaba sin resolver y se dibujaba con las matrices del fotograma real. El panel y sus capas de brillo (sin escritura de profundidad, prueba `LEQUAL`) sí se movían a la cámara de la imagen intercalada. La pantalla y lo que la rodea dejaban de coincidir en profundidad y su contenido quedaba tapado u oculto en esa imagen. Al siguiente fotograma el dibujo ya tenía pareja y volvía a verse. Con la cámara quieta las dos posiciones coinciden, por eso solo pasaba al girar.

Corrección (`gx/frame_interpolation.cpp`, al resolver las ranuras de paleta): si una ranura no encuentra origen entre los dibujos emparejados y hay estimación del movimiento de la cámara, se busca en el fotograma anterior una matriz de paleta que, movida exactamente por ese movimiento (`moves_with_camera`, tolerancia 0,002), dé la actual. Eso solo ocurre con una pieza del escenario quieta respecto al mundo, y esa matriz se usa como su posición anterior. Un hueso animado, como los brazos de Samus, no cae dentro de la tolerancia y sigue como antes, en el estado del fotograma. Coste: la lista de ranuras del fotograma anterior se arma una sola vez, y solo cuando alguna paleta queda sin resolver.

**Recaída del 14 de noviembre de 2026 (corregida y comprobada por el usuario ese mismo día).** Con el build `b526af29` el usuario volvió a ver el parpadeo «a veces, no siempre». Las cuatro capturas F4 (`interp_20261114_125948`, `_132158`, `_132159`, `_132208`) muestran el mismo síntoma: en algunas intercaladas (p. ej. la 28, 42, 64, 73 y 137 de la última) todas las pantallas verdes de la consola salen casi negras y las reales vecinas están bien. Causa: la búsqueda anterior usaba solo `cameraDelta`, el movimiento que gana la votación entre dibujos únicos. En esta escena la nave vuela, así que la cabina y el exterior (naves, planeta) tienen movimientos rígidos distintos, y la votación, que se hace con los dibujos del primer segmento del fotograma (el corte del lote varía), a veces elige el exterior. Las paletas nuevas de las pantallas no encuentran entonces su origen. Corrección: `estimate_camera_delta` guarda hasta 4 movimientos rígidos distintos de todos los segmentos (`motionClusters`) y la búsqueda prueba primero `cameraDelta` y luego cada uno de ellos. El usuario giró la cabeza en la cabina con la interpolación activa y el parpadeo ya no aparece (prueba visual, sin captura F4). Para futuras recaídas, el build de prueba escribe durante una captura F4 `[interp-still] lookups= unresolved= by_other_motion= camera_vote= motions=` por fotograma: `unresolved` distinto de 0 en la cabina señala una paleta nueva que no se pudo colocar.

Descartado por el camino, con pruebas del usuario y capturas F4 (la tabla de interruptores de cada prueba quedó fuera del código):

- Interpolar las paletas quietas por el arco de la cámara en vez de por coeficientes: no cambió nada.
- Girar con la cámara las luces en espacio de vista: técnicamente correcto, pero no era la causa. Se retiró para no cambiar la iluminación sin necesidad; queda como posible mejora.
- Decodificar las texturas CMPR en cada imagen del grupo.
- Copias del EFB, el HUD del visor (otra cámara en perspectiva), el ubershader (ningún dibujo lo usó), los efectos (SSAO, iluminación del mundo, «Fix glow ghost copies»), las matrices de textura, el V-Sync, la baja latencia y el rasgado.

Verificación: el usuario confirmó a 120 en la nave que el parpadeo desapareció. Replay `hangar_i120_off` de 4 minutos en Linux con el build final: sin errores, 114 de media, y las bajadas a 60 son las sondas del controlador de tasa, que ya aparecían antes.

## A 60 sin interpolación: el contador marca 60 y a ratos se ven menos imágenes (14 de noviembre de 2026)

Informe del usuario: con la interpolación apagada, a veces siente que pasan menos imágenes aunque el contador marque 60, incluso dentro de una misma sala, que unas veces va fluida y otras no.

**Qué mide el contador.** «FPS» cuenta las llamadas a `Present` que terminan bien en el último segundo (`record_successful_present`, `snapshot_present_timing` en `aurora.cpp`). Es lo que el juego entrega, no lo que el monitor enseña. Con la superficie en `Mailbox` (Vulkan) o `Immediate`, `Present` nunca espera al monitor, así que el contador marca 60 aunque el monitor repita una imagen y no llegue a enseñar la siguiente.

**Por qué se pierden imágenes.** Es la misma causa que a 120 (sección «Imágenes sincronizadas con el refresco del monitor»), que solo se había corregido con la interpolación activa:

- Sin interpolación no hay calendario: Prime presenta desde su retrazado con `aurora_set_present_schedule(0, 0)` y cada imagen sale en cuanto termina de codificarse.
- Ese instante cae en un punto cualquiera del refresco del monitor, y el punto se mueve: el reloj VI va a 60,004 Hz (`[prime-vi-cadence]`) contra los 60,000 del modo exclusivo (`Exclusive fullscreen requested at 1920x1080 60.000 Hz`), y además cada escena tarda distinto en dibujarse.
- Mientras las entregas caen cerca de un refresco, un milisegundo decide: dos imágenes en el mismo refresco (la primera no se ve nunca) y ninguna en el siguiente (la anterior se ve 33 ms).
- En un modo de 60 Hz el fallo es más visible que a 120: la imagen se pierde entera. A 60 imágenes sobre 120 Hz solo cambia el reparto (8 y 25 ms en vez de 16 y 16).

Simulación con los relojes medidos (`RenderPolicyRefreshAlignment.SixtyImagesOnASixtyHzMonitorWithoutInterpolation`, 10 minutos, imágenes listas ±2 ms): sin alinear, 1.638 repeticiones y 1.641 imágenes nunca mostradas, concentradas en los tramos en que los dos relojes se cruzan (uno cada ~4 minutos); alineado, 2 (las que obliga la diferencia de relojes).

**Qué se hizo.**

- Opción nueva `[video] display_sync` (F1 > Video, «Sync the 60 images to the monitor's refresh»), apagada por defecto. Solo actúa con la interpolación apagada; la de la interpolación sigue siendo `frame_interpolation_display_sync`.
- `vi.cpp` pasa a Aurora el reloj de fotogramas del juego (`aurora_set_present_frame_clock`: último retrazado y periodo VI) cuando presenta sin calendario. No cambia cuándo se sella ni se codifica nada.
- `encode_sealed_frame` da a la imagen un tiempo estable (frontera VI más un desfase que sigue el lado tardío de cuándo están listas) y el presentador la lleva a la rejilla del monitor con el mismo `policy::align_to_refresh`. No pasa por la puerta de margen del control de ritmo, que es de la interpolación; la pausa por imágenes tardías (`note_alignment_lateness`) sí se aplica.
- Fase propia (`policy::native_rate_align_tuning`): la imagen sale 7 ms antes del refresco siguiente en vez de al 20 % del intervalo. En un modo de 60 Hz es el 58 % del intervalo; a 120 Hz o más queda el 20 % de siempre.
- El observador del refresco (`display_refresh.cpp`) corre también con la interpolación apagada si la opción está activa. Windows: DXGI `WaitForVBlank`. Linux (16/11/2026): X11 Present con la hora del vblank, o la espera del driver de NVIDIA con un solo monitor; detalle y límites en "Medición del refresco en Linux" de [linux_port.md](linux_port.md). Donde no hay fuente precisa (Wayland nativo, NVIDIA con varios monitores) el juego sigue a 59,94 Hz con su reloj, a la velocidad de la consola.
- Build de prueba: el contador añade una línea «Seen: N uneven: M (Hz)» con lo que el monitor enseñó en el último segundo, y el registro escribe `[display-cadence-est]` cada 10 s (`presents`, `never_seen`, `held_refreshes`, `early`, `near_refresh_edge`, `mean_phase`). Es una estimación: compara el instante de cada `Present` con el refresco medido (`policy::note_presented_image`); una imagen que la GPU termina después de su `Present` cuenta un refresco antes de lo real. La lectura exacta de DXGI (`WII_COMPILED_QA_DISPLAY_CADENCE`) solo existe con Direct3D 12.

**Coste.** La imagen espera a su punto del refresco: en la simulación, 11,7 ms de media desde que está lista, más los 7 ms hasta el refresco. Sin alinear la espera media hasta el refresco es de 8,3 ms, así que la opción añade unos 10 ms de latencia de media a 60 Hz (menos en un monitor de 120 Hz). Por eso queda apagada por defecto.

**Estado (14/11/2026).** Compilado en el build de prueba de Windows (`Corruption_3 PC.exe`; el anterior queda como `Corruption_3 PC.before_display_sync.exe`). Mismas DLL importadas. `render_policy_tests`: 63 de 63. Sin probar en pantalla: no se lanzó ninguna repetición QA porque el usuario estaba en el PC; la prueba es suya, con la línea «Seen» del contador. Trilogy no está regenerado (`make_title_tree.py`). Al añadir a `gx_test_stubs.cpp` los dos símbolos que impedían enlazar `gx_fifo_tests` (`ssao_effects_active`, `g_smoothIndirect`) aparecieron tres fallos anteriores a este cambio y ajenos a él: `ShaderGolden.GeneratorOutputIsStableForEveryShippedRecipe` (21 shaders), `UberShader.GoldenHashesOfEveryUberKey` y `GXFifoTest.CopyTexClearDoesNotOverlapFractionalLeftEdge`. No se regrabaron los golden.

**Alternativas.**

- V-Sync (`[video] vsync`, Fifo): también quita las repeticiones, con una cola de imágenes y más latencia.
- Atar el reloj VI al refresco del monitor (variar el periodo VI unas décimas por mil para que el retrazado caiga siempre en la misma fase): quitaría las repeticiones sin latencia añadida, pero cambia la velocidad del juego (60,004 → 60,000 Hz, o 59,94 en esos modos) y toca el audio. Va contra la política de fotogramas tal como está escrita; no se hizo y necesita una decisión del usuario.
- En exclusiva, mantener los 120 Hz del monitor en lugar de pedir el modo de 60 Hz: cada imagen ocuparía dos refrescos y un fallo de fase sería un reparto desigual, no una imagen perdida. No se cambió.

## Velocidad de la consola y reloj del juego enganchado al monitor (14 de noviembre de 2026)

Decisión del usuario: el juego debe ir a la velocidad con la que se fabricó y, además, ajustarse al refresco del monitor de cada jugador, sin imágenes retrasadas ni adelantadas. Sustituye la redacción anterior de la política de 60 Hz (`AGENTS.md`).

**Lo que se comprobó antes de tocar nada.**

- El bucle del juego (`0x802EBAF4`) mide el tiempo con `OSGetTime` (reloj del PC), pero ejecuta siempre al menos un paso de 1/60 s (`lbl_806795F8`) por vuelta y pone el acumulador a cero cuando su cambio en dos fotogramas es menor de 50 µs (`lbl_806825A8`). En la práctica es un paso de lógica por retrazado: la velocidad del juego es la del VI.
- La consola NTSC genera el retrazado a 60000/1001 Hz (59,94). El port usaba 16.666 µs (60,0024 Hz, medido 60,003-60,004 en `[prime-vi-cadence]`): un 0,1 % más rápido que la consola.
- El audio no depende del VI: el DMA de audio corre con el temporizador del PC y ya sigue a la tarjeta de sonido hasta ±0,1 % (`AiClockFollower`, `audio.cpp`). El enganche no cambia tono ni procesado; solo la relación entre imagen y sonido, que pasa a ser la de la consola.
- RetroAchievements cuenta un fotograma por retrazado (`PrimeAchievements::Frame` en `AdvanceRetrace`): nada cambia.

**Qué se hizo.**

- `vi.cpp`: el periodo VI base es 16.683.333 ns (59,94 Hz; PAL 20 ms) y se guarda en nanosegundos. En cada retrazado pide el periodo siguiente a `aurora_next_frame_period(frontera, nominal)`.
- `policy::next_frame_period` (`render_policy.hpp`): si un número entero de refrescos del monitor está a menos del 0,15 % del fotograma de la consola (`kFrameLockTolerance`), el fotograma dura exactamente esos refrescos y su frontera se lleva, como mucho un 0,2 % por fotograma (`kFrameLockSlew`, 2 ms por segundo), a un punto fijo antes de un refresco. Fuera de la tolerancia (75, 144, 165 Hz), con refresco variable o sin medición, queda el periodo de la consola.
- El punto fijo: la frontera cae antes del refresco lo que tarda una imagen en llegar a su `Present` tras su frontera más 7 ms. Cómo se mide ese tiempo y qué pasa con las imágenes que llegan antes o después se rehízo el 15 de noviembre: ver «Doble comprobación» más abajo. Mientras el reloj está enganchado, la opción `display_sync` no retiene nada.
- Con interpolación: el calendario de las imágenes intercaladas ya cuelga del VI, así que 2 imágenes por fotograma sobre 120 Hz encajan exactas y la sincronía de la interpolación deja de tener que saltar un refresco cada cierto tiempo.
- Pantalla completa exclusiva (`window.cpp`): pide el modo de la familia de la consola (59,94 Hz, o 119,88 con la interpolación a 120). Si el monitor lo ofrece, la velocidad es exacta y cada imagen tiene su refresco; si no, SDL da el más cercano (60 o 120).
- Opción `[video] refresh_lock` (F1 > Video, «Follow the monitor's refresh»), activada por defecto. F1 dice a cuántos fotogramas por segundo va y la diferencia con la consola. `[refresh-lock]` en el registro al enganchar y al soltar.

**La misma velocidad en cualquier monitor y modo de ventana (paso de lógica proporcional).** Petición del usuario tras ver +0,10 % en ventana (escritorio a 120,003 Hz) y 0 % en exclusiva (59,94 Hz): la velocidad no puede depender del modo de ventana, también por RetroAchievements.

- El motor recibe la duración del paso como parámetro: `fn_802EA018` carga en cada vuelta `lbl_806795F8` desde `lbl_8068258C` (1/60 s) o `lbl_80682588` (0,02 s, PAL), y el bucle se lo pasa a todas las actualizaciones. El código traducido lee esa constante de la memoria del juego, y solo esa función la lee.
- `ApplyPrimeLogicStep` (`vi.cpp`) escribe en `0x8068258C`, en cada retrazado, `(1/60) × periodo del fotograma / periodo de la consola`. Con el fotograma siguiendo a un monitor de 60,000 Hz son 60 pasos de 0,016650 s por segundo: un segundo de juego tarda 1,001 s reales, como en la consola. Sin enganche el paso vuelve a ser 1/60 exacto.
- Solo se escribe si el valor que hay es el del juego (entre 0,99 y 1,01 de 1/60) y el periodo está a menos del 0,5 % del de la consola. Solo RM3E01 (Trilogy tiene otra dirección: pendiente).
- El acumulador del bucle queda igual que en la consola: cada fotograma real dura 16,7 µs más que el paso.

| Monitor (modo en uso) | Enganchado | Imágenes por segundo | Velocidad del juego frente a la consola |
|---|---|---|---|
| 59,94 / 119,88 / 239,76 Hz | Sí | 59,94 | Exacta, paso de 1/60 s |
| 60,000 / 120,000 / 240,000 Hz | Sí | 60,00 | Exacta, paso un 0,1 % más corto |
| 75, 144, 165 Hz, refresco variable, Linux | No | 59,94 | Exacta, con el reparto desigual propio de esas tasas |
| Opción apagada | No | 59,94 | Exacta; en un monitor de 60,000 Hz se repite una imagen cada ~17 s |

Lo que no se compensa: el código que cuenta fotogramas en lugar de usar el paso. En los datos del DOL hay 12 constantes 1/60 y 36 constantes 60,0 (más las de los RSO); las que sean contadores por fotograma, y los contadores de fotogramas de RetroAchievements, van al ritmo de las imágenes: un 0,1 % más rápidos en un monitor de 60,000 Hz. La versión PAL del propio juego tiene esa misma diferencia, con un 20 % en lugar de un 0,1 %. Con un paso distinto de 1/60 los resultados en coma flotante no son idénticos bit a bit a los de la consola.

**Pruebas.** `RenderPolicyFrameLock.*`: 10 minutos simulados contra 60,000, 59,940, 120,002 y 239,998 Hz con la medición del refresco a ±30 µs y las imágenes listas ±2 ms: ninguna imagen perdida ni repetida de más tras los primeros 10 s; monitores que no son múltiplo, sin enganche. Sin probar en pantalla.

**Riesgos y pendientes.**

- Toca la generación del retrazado, de la que dependen el ritmo del juego y el vigilante de cuelgues. Si algo va mal, `refresh_lock = false` deja el reloj propio (ya a 59,94).
- Pasos dobles de lógica: medido el 15 de noviembre, no los hay (un paso por retrazado en 480 s de partida). Ver «Doble comprobación».
- Linux y Trilogy: el periodo base de 59,94 les llega al recompilar; el enganche solo existe en Windows. Trilogy no está regenerado.
- Las repeticiones QA van por número de fotograma y no cambian; sus medidas por tiempo de pared son un 0,1 % más largas.

## Doble comprobación de velocidad, reparto y latencia (15 de noviembre de 2026)

Petición del usuario antes de publicar la 0.1.7: confirmar que el juego va a la velocidad real en todos los modos de ventana, de la forma más eficiente y sin latencia, y que la base sirve también para los 120 nativos.

**Velocidad: confirmada.**

- Bucle `0x802EBAF4` (Ghidra) y constantes del DOL original: paso `lbl_8068258C` = 1/60 s, umbral `lbl_806825A8` = 50 µs, valor de reinicio `lbl_80682594` = 0. En la consola el acumulador gana 16,7 µs por fotograma, 33 µs en dos: por debajo del umbral, así que se pone a cero cada fotograma y nunca hay un paso de más. Un segundo de juego tarda 1,001 s.
- En el port, con la sonda de funciones: las funciones que corren una vez por paso dan 1,00000 llamadas por retrazado en 96 ventanas de 5 s (480 s de partida del usuario, ventana, escritorio a 120,004 Hz). Sin pasos dobles.
- Recorrido `hangar` reproducido en los tres modos (misma tarde, mismo build):

| Modo | Monitor medido | Fotogramas por segundo | Paso de lógica | Velocidad frente a la consola |
|---|---|---|---|---|
| Ventana | 119,997 Hz, 2 refrescos por fotograma | 59,998 | × 0,99903 | Igual |
| Sin bordes | 120,006 Hz, 2 refrescos por fotograma | 60,003 | × 0,99895 | Igual |
| Exclusiva | 59,941 Hz, 1 refresco por fotograma | 59,941 | 1/60 s | Igual |
| 120 nativos, sin bordes | 119,999 Hz, 1 refresco por fotograma | 119,999 | (1/120 s) × 0,9990 | Igual |

La velocidad es el producto de las dos columnas centrales y sale la de la consola en todas las filas: el paso se escribe en cada retrazado en proporción al periodo, también mientras el reloj se mueve.

**Reparto de las imágenes: tenía dos fallos.** En esa partida del usuario, con el contador en 60, el 19 % de las imágenes no ocupaba su sitio en el refresco (44.325 imágenes: 449 nunca vistas, 4.400 refrescos de más, 3.669 mostradas un refresco antes; 2 ventanas limpias de 74). En la reproducción del recorrido, el 12,8 %.

1. *El reloj perseguía a los fotogramas lentos.* El tiempo «imagen lista» subía de golpe con cada fotograma lento y bajaba despacio; la frontera solo puede moverse un 0,2 % por fotograma, así que el reloj iba casi siempre al límite de corrección (108 de 150 muestras del paso en ±0,2 %).
2. *Las imágenes que estaban listas antes de lo habitual salían un refresco antes.* En un monitor de 120 Hz con 60 fotogramas el margen de 7 ms dejaba 1,3 ms hasta el refresco anterior. La imagen adelantada se veía un refresco antes y la siguiente parecía tardía.

**Qué se cambió** (`render_policy.hpp`, `aurora.cpp`, `vi.cpp`):

- La medida se toma en la llamada a `Present` (`note_frame_lock_present`), no al sellar el fotograma.
- `policy::frame_lock_not_before`: una imagen no se presenta antes de que empiece el intervalo de su propio refresco. Espera con la copia ya enviada a la GPU. No añade latencia: se ve en el mismo refresco que le tocaba. En un monitor de 60 Hz casi nunca actúa; en uno de 120 retiene más de la mitad de las imágenes entre 0,2 y 6 ms.
- `policy::note_frame_ready`: el adelanto del reloj sigue el lado tardío de los últimos 512 fotogramas (cuantil 0,99), porque llegar antes ya no cuesta nada y llegar tarde cuesta un refresco. Con media y desviación quedaba un 3-5 % de imágenes tardías.
- Límites para no pagarlo con respuesta: el adelanto no pasa de medio fotograma más allá de donde está la mayoría (cuantil 0,85), y el total (`policy::frame_lock_lead`) no pasa de un fotograma. La consola muestra cada fotograma durante el periodo siguiente a su retrazado; el port no lo muestra más tarde de lo que eso habría terminado.
- Los fotogramas que el juego termina después de su frontera (retrazado entregado con más de 1,5 ms de retraso) se presentan en cuanto están, pero no cuentan para el adelanto.

**Por qué varía tanto el tiempo hasta `Present`.** No es el juego: menos del 0,4 % de los fotogramas se terminó tarde. Es el trabajo que le queda al port cuando llega el retrazado: el hilo decodificador de GX aún tiene comandos del fotograma por procesar y el retrazado espera a que acabe (`[prime-present-slow]`: retrazado entregado a 0,1-0,3 ms, entrada a la presentación a 8-16 ms). En el hangar del PC de pruebas (i7-4790, build de prueba con traza de rendimiento): 4-5 ms para la mayoría y 12-20 ms para uno de cada quince; en menús, 2-3 ms. Reducir esa cola es trabajo de rendimiento aparte y bajaría la latencia en escenas pesadas.

**Resultados** (recorrido `hangar`, 24.000 fotogramas por pasada, estimación del lado de la CPU `[display-cadence-est]`; las pasadas de la tarde tuvieron el PC más cargado que las primeras):

| Versión | Ventana | Sin bordes | Exclusiva |
|---|---|---|---|
| Antes | 12,8 % fuera de sitio | sin medir | sin medir |
| Reloj en reposo + retención (media + 2 desviaciones) | 4,7 % | 3,8 % | 2,6 % |
| Cuantil 0,99 sin límites | 0,9 % | 1,0 % | 0,5 % |
| Cuantil 0,99, medio fotograma como máximo | 2,7 % | 2,8 % | 1,8 % |
| Final: además, adelanto total de un fotograma como máximo | 1,7 % | sin medir | 2,1 % |

Las dos últimas filas no son comparables al detalle entre sí ni con las anteriores: entre pasadas cambió la carga del PC (de 2 a 16 ventanas de 5 s por debajo de 59 FPS en el mismo recorrido), y la pasada final en exclusiva perdió el modo de pantalla dos veces a mitad (55,9 FPS de media). Lo que sí se sostiene: del 12,8 % inicial a un 1-3 %, con el adelanto acotado.

Con el PC al límite el adelanto sin límites llegaba a 23,7 ms (16,7 + 7) en las escenas pesadas; de ahí los límites. En las ventanas ligeras (menús, pasillos) todas las versiones dan 0 imágenes fuera de sitio.

**Latencia.** Con el reloj enganchado, desde el retrazado hasta el refresco que muestra la imagen pasan `adelanto` ms: 9,5-10 en escenas ligeras (2,5-3 de preparación + 7 de margen) y hasta 16,7 en las pesadas. Sin enganche la imagen sale cuando está y espera al refresco que toque: de media medio refresco (8,3 ms a 60 Hz, 4,2 a 120) más su preparación, con el reparto desigual. V-Sync no interviene ni hace falta.

**Lo que no se puede medir desde aquí.** Cuánto tarda la GPU en terminar la imagen después de `Present`. Los 7 ms de margen (`kNativeAlignMarginNanos`) lo cubren en una GPU que dibuja el fotograma en menos de eso; con ajustes que le cuesten más, la imagen pasa al refresco siguiente, de forma estable salvo que su tiempo quede justo en el borde. Las consultas de tiempo de WebGPU cambiarían las características del dispositivo y con ellas la caché de shaders; PresentMon necesita permisos de administrador. La línea «Seen/uneven» del build de prueba tiene la misma limitación.

**120 nativos.** El mismo código: un refresco por fotograma en un monitor de 120 Hz, adelanto limitado a 8,3 ms. Comprobado que engancha (119,999 fotogramas/s) y mantiene la velocidad. En el PC de pruebas el juego no llega a 120 en el hangar (89 de media) y el 21 % de las imágenes pierde su refresco: es límite de la máquina, no del reloj. La reproducción no sirve para juzgar más, porque las entradas grabadas van por fotograma.

**Pruebas.** `RenderPolicyFrameLock.*` (69 pruebas en total en `render_policy_tests`, todas pasan): imágenes que llegan pronto esperan a su refresco a 60, 120 y 240 Hz sin ninguna fuera de sitio; el adelanto cubre un fotograma lento de cada quince; el estimador sube con los primeros fotogramas tardíos, baja al salir de la escena y respeta los límites.

**Diagnóstico (solo build de prueba).** Cada 10 s: `[refresh-lock-est]` (reloj en reposo o persiguiendo, adelanto, imágenes retenidas, las que no llegaron a su refresco), `[refresh-lock-ready]` (percentiles del tiempo hasta `Present`) y, las primeras 400 veces, `[prime-present-slow]` y `[refresh-lock-slow]`. Para comparar: `WII_COMPILED_QA_LOCK_QUANTILE`, `WII_COMPILED_QA_LOCK_MARGIN_MS`, `WII_COMPILED_QA_NO_RATE_PROBE=1` (apaga la sonda de funciones, que frena el build de prueba) y `qa_replay.ps1 -Video "display_mode=exclusive"`.

## Prioridad del usuario (17 de noviembre de 2026)

**El trabajo de FPS altos se centra en los 120 nativos**, no en la interpolación. La interpolación se mantiene tal como está, para los PCs que no sostienen 120, pero no es prioridad. Los 120 nativos ya están en la 0.1.7 publicada como opción experimental: F1 > Video > «Native 120 frames per second (experimental, applies at restart)», clave `[video] native_120fps`. Lo siguiente es buscar y corregir lo que avanza por imagen dibujada en vez de por tiempo, empezando por las animaciones de menús y del casco (iconos y HUD), que van al doble. La sonda `[rate-probe]` de abajo es la herramienta.

README y CHANGELOG públicos distinguen ya los dos modos:

| | Qué hace | Coste principal | Logros |
|---|---|---|---|
| 120 nativos | el juego calcula y dibuja 120 imágenes reales a la velocidad de la consola | CPU (el doble de trabajo del juego) y el doble de imágenes que dibujar | apagados |
| Interpolado | la lógica sigue a 59,94 y se intercalan imágenes al presentar | GPU (cada imagen intercalada), algo más de latencia | disponibles |

## 120 nativos: destellos de la sala de tiro que duran el doble (29 de noviembre de 2026)

**Síntoma (usuario, 29/11/2026).** En la primera sala, los blancos de práctica caen y dejan destellos que tardan "un par de segundos" en irse a 120 nativos; a 60 desaparecen casi al momento. Los FPS de esa sala bajan a 70-90.

**Medida.** Sonda `[rate-probe]` con 193 funciones del sistema de partículas (`0x80355000`-`0x80365000`, etiqueta `particles`) y `CAnimData::AdvanceParticles`. Dos sesiones del usuario en la sala de tiro: `/mnt/mp3port/builds/qa/manual/tiro_120_1129_191332` y `tiro_60_1129_192128` (91 ventanas de 5 s cada una; comparación en `/mnt/mp3port/analysis/tiro/compare.txt`, script `agg.py`). A 120 se actualizaban unos 6.240 generadores por segundo frente a 1.330 a 60 (4,7 veces), es decir, más del doble de sistemas vivos a la vez: de ahí también parte del bajón.

**Causa (RM3E01, `CElementGen::InternalUpdate` = `fn_80359390`, mismo esquema que en Prime 1).** El generador avanza en fotogramas fijos de 1/60 s (`lbl_805851A8+0x10`). En cada fotograma llama a `UpdateChildParticleSystems` (`fn_8035B418`) con 1/60. Después, si su tiempo (`+0x90`) no coincide con el del último fotograma (`+0x88` × 1/60), da a los hijos (chispas, estelas, electricidad) el tiempo sobrante, `dt − fotogramas/60`; si coincide, iguala su tiempo al del fotograma y no les da nada. Con dt = 1/120:

- primera llamada: un fotograma, hijos +1/60; sobrante 1/120 − 1/60 → hijos −1/120;
- segunda llamada: ningún fotograma, los tiempos coinciden → hijos 0.

Los hijos avanzan 1/120 cada 2/120 s, a la mitad de velocidad, y viven el doble. A 60 el sobrante es siempre 0 y las dos ramas dan lo mismo. La sonda lo confirma: `fn_8035B418` recibe f1 = 0,016667 en todas las llamadas positivas a 120 (las negativas no entran en la media) y se llama una vez por llamada a `fn_803591BC`/`fn_80359390`.

**Corrección (`tools/prepare_prime_runtime_hooks.py`, `0x80359390`).** En la rama que iguala los tiempos (`loc_8035973C`), con `VI_HLE_NativeRateFactor() != 1` y un sobrante de al menos `lbl_805851A8+0x20` (1/60000), salta a la otra rama (`loc_8035974C`), que da el sobrante a los hijos y guarda la misma escala 1,0 (el tiempo ya está igualado). A 120 los hijos reciben entonces +1/60 − 1/120 + 1/120 = 1/60 cada dos llamadas, como el padre. A 60 no se ejecuta: el código del juego queda igual que el original. Validado por el usuario en la sala de tiro (sesión `tiro_120_fix_1130_193046`, 30/11/2026): los destellos desaparecen casi al momento, como a 60.

## 120 nativos: blancos de la sala de tiro que se quedan flotando (30 de noviembre de 2026)

**Síntoma (usuario, 30/11/2026).** A veces un blanco derribado sale volando y se queda quieto en el aire; solo vuelve a moverse si se le dispara otra vez o cuando empieza a desaparecer. A 60 no pasa. Capturas F7 en `/mnt/mp3port/builds/qa/manual/profile/UserData/Logs/captures/capture_20261130_1939*` (sesión `tiro_120_fix_1130_193046`).

**Causa (RM3E01, leída con Ghidra sobre el `main.dol` original y en `decomp/build/RM3E01_00/asm`).** Los blancos son `CScriptDebris` (vtable `0x805959D8`). La gravedad es una fuerza constante (`+0x190..0x198` = (0, 0, −peso × propiedad `+0x80`)), así que `CPhysicsActor::WillMove` (`fn_801385F4`) no los para. Lo que los para es su `Think` (`fn_80205B50`): mientras el bit "movible" (`+0x15C` bit 7) está puesto, guarda la rapidez de cada paso en un historial de **8 muestras** (`+0x2B4` cuenta, `+0x2B8` valores). Si la media (`fn_8020670C` → `fn_80206764`) baja de la propiedad `+0x84`, llama a `fn_80207870`, que borra ese bit. `CGameCollision::Move` (`fn_800A2868`) deja entonces de mover el objeto hasta que algo lo reactiva, como un disparo. Las 8 muestras abarcan 8/60 s en consola y 8/120 s a 120 nativos. En lo alto de un vuelo la rapidez pasa cerca de cero; con la mitad de ventana la media baja del límite y el blanco "descansa" en el aire.

**Corrección (`tools/prepare_prime_runtime_hooks.py`, `0x80205B50`).** Con `VI_HLE_NativeRateFactor() != 1`, el bloque del historial (`loc_80206478`) solo se ejecuta en los pasos pares de la vida del objeto (`round(+0x2D8 / lbl_8068258C)`). Las 8 muestras vuelven a estar separadas 1/60 s y a cubrir 8/60 s, como en consola. A 60 no cambia nada. Validado por el usuario en la sala de tiro (sesión `tiro_flotan_1130_210246`, 30/11/2026): ningún blanco se quedó flotando.

**Trilogy (R3ME01 MP3) y publicación.** Las dos correcciones llegan al MP3 de Trilogy por la reescritura de `make_title_tree.py`: `0x80359390` → `0x803571E8`, `0x80205B50` → `0x80202660`, `lbl_8068258C` → `0x806746A4`, con las etiquetas internas trasladadas y las instrucciones esperadas iguales en el DOL de Trilogy. Entran en la v0.1.9.

## 120 nativos sin interpolación: evaluación y prueba privada (14 de noviembre de 2026)

Pregunta del usuario: ya que el paso de lógica se puede cambiar (lo hace la versión PAL), ¿conviene desbloquear 120 FPS reales, con la versión PAL como referencia?

Qué dice el código:

- No hace falta el disco PAL: el DOL de RM3E01 ya lleva el camino de 50 Hz. `fn_802EA018` elige el paso 0,02 s o 1/60 s según una bandera (`lbl_8067DF01`), y esa bandera solo se consulta en 11 sitios del DOL. Todo lo demás recibe el paso como parámetro. Es buena señal: el motor es en su mayor parte independiente de la tasa.
- Lo que no usa el paso (contadores por fotograma; hay 12 constantes 1/60 y 36 constantes 60,0 en los datos del DOL, más las de los 74 RSO) va un 17 % lento en PAL 50 y nadie lo corrigió. A 120 iría al doble: eso sí se nota y habría que encontrarlo y corregirlo caso por caso, sin código fuente.
- Coste: dos pasos de lógica y dos dibujados por fotograma de consola. En el i7-4790 del usuario el hilo del juego ya está ocupado el 85 % a 60 en las salas pesadas (F8 del 7 de noviembre), así que ahí no puede sostener 120 nativos; el bucle del juego haría entonces dos pasos por imagen (60 imágenes con más carga que hoy).
- RetroAchievements cuenta fotogramas a 60 por segundo: habría que evaluarlo una vez por fotograma de consola (hecho en la prueba) y aun así los logros que dependan de contadores del juego por fotograma cambiarían.

**Primera prueba del usuario (14/11/2026, 20 min).** Cámara, acciones y animaciones correctas a 120 reales; los menús y los elementos del casco van mucho más rápido. Los seis llamadores de `CGuiFrame::Update` (`0x80435CE0`) le pasan el tiempo que reciben, sin un 1/60 propio, así que lo acelerado está más abajo (animaciones de widgets por fotograma) o en otro origen del tiempo. Sonda privada `[rate-probe]` (`hle/prime_rate_probe.cpp`, lista `config/RM3E01_00/qa_rate_probe.json`: 241 funciones que leen constantes 30/60/1/30/1/60, la cadena de `CGuiFrame::Update` y los métodos con Gui/Hud/Pause/Scan/Visor/Menu en el nombre): llamadas por segundo y por retrazado y el f1 que reciben, cada 5 s. Se compara la misma pantalla a 60 y a 120 nativos. Temporal: se quita al terminar este trabajo.

**Primera ronda de la sonda (14/11/2026, 60: 91 ventanas de 5 s; 120 nativos: 292).** A 120 las imágenes van a 113 por segundo de mediana con los retrazados a 120,00 y el paso a 0,008308 s. Las actualizaciones con tiempo reciben la mitad por llamada y se llaman una vez por paso: `CGuiFrame::Update` (0,01665 → 0,00833), los cuatro llamadores medidos (HUD `0x801C84A4`/`0x801C2E0C`, `0x80021B98`, `0x800D1FDC`), `CGuiCursor::Update`, `CGuiLinkHighlight::Update`, `CWebInterface::UpdateWebInterface`, `CAutoMapper::Update`, `CSamusHud::DisplayHudMemo` y el bucle de subpasos `0x802734D0`/`0x8027351C`. El tiempo de la interfaz es correcto. Lo que se acelera avanza al dibujar: `CGuiFrame::Draw` (`0x80435AE0`, 3 veces por imagen en los dos modos) recorre las listas de widgets y llama a su dibujo por la tabla virtual (`+0x24`), y esos widgets no tienen símbolo. Segunda ronda: todas las funciones del rango de la biblioteca de interfaz (`0x80430000`-`0x80450000`, 491) añadidas a la sonda.

**Reglas del usuario (14/11/2026) para los 120 nativos.**

- La velocidad del juego original en todos los casos, también con bajones de rendimiento, en la medida de lo posible. El bucle del juego ya lo hace (acumula el tiempo real y ejecuta los pasos que caben); lo que vaya por fotograma dibujado hay que corregirlo para que tampoco dependa de las imágenes que dé el PC.
- RetroAchievements solo con la lógica a la tasa de la consola (59,94 pasos por segundo: 60 normal, con o sin interpolación). Nunca a 120 nativos: `vi.cpp` no evalúa `PrimeAchievements::Frame` con `NativeRateFactor() != 1`. Cuando los 120 nativos sean una opción, F1 debe desactivar los logros mientras esté activa, como hace con el FOV.
- La interpolación se mantiene. Cuando exista la opción, F1 explicará: 120 nativos para PCs que sostienen 120 imágenes reales (movimiento y respuesta reales a 120, sin logros); interpolados para PCs que no llegan (lógica a 59,94, logros disponibles, algo más de latencia).

Prueba privada, solo build de prueba: `recomp/qa/try_native_120.ps1` (variable `WII_COMPILED_QA_NATIVE_120=1`). El periodo VI pasa a la mitad (119,88 Hz) y el paso a 1/120 s con los mismos mecanismos del enganche; RetroAchievements se evalúa en retrazados alternos. No ajusta nada del juego. Sirve para ver qué va al doble de velocidad y cuánto aguanta el PC. Interpolación apagada y ventana o sin bordes en un escritorio de 120 Hz.

## Lo que queda por comprobar

El usuario tiene un monitor de 120 Hz desde el 7 de noviembre y ese mismo día quitó el límite de 60 del driver (`[frame-limit] ... off`): ya juega a 120 en pantalla. Sigue pendiente:

- La fluidez real y el rasgado a 120, 144 o más. La cadencia está probada por tests y por el presentador simulado, no a ojo.
- La latencia percibida al apuntar.
- Pantalla completa exclusiva a más de 60 Hz. En ese modo, con interpolación, se quita el V-Sync forzado porque `Mailbox` ya evita el rasgado; está sin ejercitar.
  - 14 de noviembre de 2026, informe del usuario (v0.1.6, Vulkan, monitor de 120 Hz): en exclusiva se quedaba a 60 y en ventana subía a 120. Causa: el juego arrancó con la interpolación apagada, así que pidió el modo exclusivo a 60 Hz (`Exclusive fullscreen requested at 1920x1080 60.000 Hz` en el log). Al elegir 120 en F1, `MonitorStopsAt60` leía el refresco del modo actual (los 60 Hz del exclusivo), dejaba el objetivo en 0 y el modo exclusivo se volvía a pedir a 60: bloqueo circular. Corregido: en exclusiva, las decisiones (apagar en monitor de 60, «Match monitor», aviso de F1) usan el modo de escritorio del monitor (`aurora_get_desktop_refresh_rate`), y si el objetivo cambia al comprobarse cada segundo se reaplica el modo exclusivo. Compilado; pendiente de prueba del usuario.
- Que `Present` ya no bloquee sin el limitador (con `Mailbox` no debería esperar al refresco).
- Sincronía con el refresco (8 de noviembre): la impresión del usuario jugando a 120; con G-Sync/FreeSync activo (debería apagarse sola por irregular, sin probar); en pantalla completa exclusiva y con monitores de 144 Hz o más; el coste de latencia (~4 ms) al apuntar. La puerta de margen podría ser demasiado estricta en un PC con carga de fondo.

Límites conocidos de la técnica:

- Solo se interpolan las matrices de los dibujos en perspectiva; una textura que se desplaza o una partícula que nace avanzan a 60 Hz.
- Un dibujo sin pareja (ni hermano con la misma matriz) se muestra en su estado final. Excepción: una paleta nueva cuyas matrices son las del fotograma anterior movidas solo por la cámara (escenario quieto) se interpola desde ellas (12/11/2026). Desde el 14/11/2026 se prueba con cada movimiento rígido del fotograma, no solo con el de la votación (cabina y exterior de la nave que vuela).
- El apuntado sigue recibiendo la entrada a 60 Hz. Una mejora posible, no hecha: girar la cámara en las imágenes intercaladas con el último movimiento del ratón, como la fase 1 del port de Prime 1.

## Cómo probarlo sin monitor rápido

Interruptores privados, solo en el build con `MKW_PRIME_QA_TOOLS`:

| Variable | Efecto |
|---|---|
| `WII_COMPILED_QA_SKIP_PRESENT=1` | No toca la superficie y retiene las imágenes si la GPU va por detrás, como haría la cola. Simula un monitor de cualquier refresco |
| `WII_COMPILED_QA_INTERP_IGNORE_MONITOR=1` | No apaga la opción en un monitor de 60 Hz ni por el límite de FPS del driver (en la simulación no se llama a `Present`) |
| `WII_COMPILED_QA_INTERP_HOLD_RATE=1` | Mantiene la tasa configurada, sin control adaptativo |
| `WII_COMPILED_QA_INTERP_SLOTS_ONLY=1` | Muestra solo imágenes intercaladas: toda captura de pantalla es una de ellas |
| `WII_COMPILED_QA_INTERP_WEIGHT_ONE=1` | Las imágenes intercaladas usan peso 1: deben ser idénticas a la real |
| `WII_COMPILED_QA_INTERP_COMPARE_EVERY=N` | Cada N grupos lee de la GPU la primera intercalada y la real y registra `[interp-compare]` con los píxeles distintos |
| `WII_COMPILED_QA_INTERP_NO_CARRY=1` | Vuelve a repetir lotes sin aplazar la cabeza del fotograma siguiente (comportamiento anterior, solo para comparar) |
| `WII_COMPILED_QA_DISPLAY_CADENCE=1` | `[display-cadence]` cada 10 s: lo que llegó de verdad a la pantalla según DXGI (imágenes mostradas, refrescos repetidos, imágenes perdidas) |
| `WII_COMPILED_QA_NO_DISPLAY_SYNC=1` | Entrega sin alinear con el refresco del monitor, para comparar |
| Tecla **F4** (o un archivo vacío `interp_request` en `UserData/Logs/captures`) | Guarda 3 s (180 fotogramas): por cada fotograma, la primera imagen intercalada y la real que la sigue, a media resolución, en `UserData/Logs/captures/interp_<fecha>/` (`interp_<n>_<fotograma>_a_inserted.bmp` / `_b_real.bmp`). En orden de nombre es lo que mostró la pantalla. Mientras dura, la tasa de imágenes se mantiene fija. Unos 260 MB por captura. Durante la captura, el registro añade `[interp-still]` por fotograma (paletas nuevas colocadas, sin colocar y colocadas con un movimiento distinto del de la votación). Solo en el build de prueba; el público no lleva el código |
| `tools/interp_capture_check.py <carpetas>` | Analiza capturas F4: marca las intercaladas con muchos píxeles más oscuros o más claros que las dos reales vecinas (parpadeo), comparando con la mediana de la propia captura. Necesita Pillow y numpy |
| `WII_COMPILED_QA_ALIGN_PHASE`, `_EARLIEST`, `_LATEST` | Fase y márgenes de la alineación (en periodos de refresco) |

El replay registra `[prime-interp]` cada 5 s y `[dxgi-present]` cada 600 llamadas. `WII_COMPILED_GPU_TIMING=1` cambia la clave de caché de Dawn y añade cientos de MB a la caché: solo para diagnóstico.

## Resultados

Replay privado `hangar` completo (23.351 fotogramas de entrada, unos 7 minutos, 1920x1080 sin bordes), RTX 3050 e i7-4790, monitor de unos 60 Hz. Todas las pruebas terminan en el mismo fotograma de entrada y con el VI a 60,00 Hz.

| Prueba | Imágenes/s (media; mín-máx) | Fotogramas reales/s (media; mín) | Notas |
|---|---|---|---|
| Opción apagada | 59,7 (46-60) | no aplica | `Immediate`, cola 1: como antes. Media del informe 59,91 |
| Antes de los cambios, 120 | 60 | 30 | La interpolación empeoraba el juego |
| 144 simulado | 141 (122-146) | 59,3; 53,8 | 0 cambios de tasa. Espaciado 6,94 ms, p95 7,40 ms |
| Sin límite simulado | 264 (92-480) | 58,8; 52,4 | 19 cambios de tasa. 126 avisos de grupos descartados por el presentador |
| Sin límite real, monitor de 60 Hz (antes de apagarla ahí) | 59,5 | 58,8; 51,0 | No pasa de 60: `Present` espera al refresco. Por eso se apaga sola |
| 120 real forzado, sin control adaptativo | 59,6 | 38,2; 35,2 | Sin cuelgues. Muestra lo que el control evita |
| Alternando apagado y encendido cada 10 s | 59,8 (56-60) | no medible | 43 cambios de modo de presentación, sin cuelgues ni errores |

Otros datos:

- Dibujos emparejados: 95-97 % de media en fotogramas de más de 100 dibujos. Ningún fotograma tuvo que duplicarse por copias del EFB a RAM.
- «Simulado» significa con `WII_COMPILED_QA_SKIP_PRESENT`: la GPU renderiza cada imagen, pero la superficie no se toca, de modo que la espera de `Present` no cuenta. En un PC real con monitor rápido el resultado estará entre esa fila y la de 120 forzado, según cuánto bloquee su `Present`.
- Sin límite cuesta más que igual al monitor: unos 0,9 fotogramas reales por segundo frente a la opción apagada en este PC, el más débil al que apunta la opción. Por eso la recomendación es «Match monitor».
- Capturas de pantalla mostrando solo imágenes intercaladas (`recomp/qa/runs/hangar_i120/20261105_014631_slots_visual2`): HUD, arma, nave y escena correctos.
- Pruebas: `test_graphics.ps1` completo (275 + 8 + 44 de Aurora, 29 del runtime, Python). Las dependencias DLL del ejecutable no cambian. Los módulos modificados compilan sin `MKW_PRIME_QA_TOOLS`, comprobado solo en sintaxis: no se generó un build público.

Evidencia: `recomp/qa/runs/` (privado) y `recomp/checkpoints/20261105_fps_altos.json`.

7 de noviembre, tras la corrección por fotogramas del juego (mismo PC, monitor principal de 120 Hz con el límite de 60 del driver, replay `hangar` de 3 a 4 minutos):

| Prueba | Imágenes/s | Notas |
|---|---|---|
| 120 real (driver a 60) | 59,95 | `Present` ~10 ms por llamada, GPU al 14 %: el control baja a 1 imagen por fotograma |
| 120 simulado | 119,5 (mín. 115) | 0 reducciones; 99,6 % de los grupos con intercaladas reales; SSAO en todas |
| 144 simulado | 141,2 (mín. 127) | Igual que antes de la corrección |
| 120 simulado, baja latencia | 119,3 (mín. 113) | |
| Opción en 120 sin interruptores (driver a 60) | 59,96 | Detecta el límite, queda apagada; F1 lo explica |
| Peso 1, comparación intercalada/real | — | 694/694 idénticas (nuevo), 385/699 (anterior) |

Pruebas: `test_graphics.ps1` completo (278 + 8 + 44 de Aurora, con tres tests nuevos de interpolación; 29 del runtime; Python). Trilogy regenerado con `make_title_tree.py` e instalado. Checkpoint: `recomp/checkpoints/20261107_interpolacion_fotogramas.json`.

## Trilogy (R3ME01)

Sus ejecutables salen de copias generadas, así que un cambio en las fuentes de RM3E01 no les llega hasta regenerar `titles/` y recompilar (`docs/trilogy_r3me01.md`). Hecho el 05/11/2026: solo hizo falta `make_title_tree.py` y Ninja, sin volver a traducir, porque desde el build anterior solo cambiaron archivos de este trabajo.

Recorrido menú → MP3 hasta la cabina de la nave, 170 s, ventana de 854x480, perfil privado (`titles/probe_runs/`):

| Prueba | Menú | MP3 | Notas |
|---|---|---|---|
| Apagada | 60 FPS | 60 FPS | `OSExec` y cortina como antes; captura de la cabina correcta |
| 144 simulado | 144 imágenes/s | 144 imágenes/s | 0 bajadas de tasa, 0 fotogramas no aptos. Modo `Mailbox` en los dos ejecutables |

Sin comprobar en Trilogy: la imagen de las intercaladas (con la simulación la ventana no se actualiza), fotogramas reales por segundo, jugar con la opción encendida y abrir F1 en estos ejecutables; el texto de la opción está en los dos binarios.

## Cuelgue del grupo de hilos de la interpolación (08/11/2026)

Síntoma: en una reproducción QA a 120 Hz (`hangar_i120` con `WII_COMPILED_QA_INTERP_IGNORE_MONITOR=1`), el juego dejó de responder a los ~80 s de partida. Ventana congelada, log detenido y CPU todavía en uso.

Captura (`capture_prime_hang.py`): el hilo del juego esperaba a `aurora_wait_for_frame_worker_sealed`; el hilo que sella daba vueltas en `std::this_thread::yield()` de `InterpolationWorkerPool::run` (`finalize_frame_interpolation+0x3525`); los hilos de trabajo estaban parados.

Causa: los contadores del grupo (`m_count`, `m_next`, `m_remaining`) eran compartidos y se reiniciaban en cada reparto. Un trabajador despertado tarde para el reparto anterior entraba en el siguiente con el `count` viejo que había leído, reclamaba un bloque de 16 del reparto nuevo y restaba más de lo que quedaba. `m_remaining` (sin signo) daba la vuelta y nunca volvía a cero.

Corrección: cada `run()` crea su propio `Job` (función, tamaño, contadores, trabajadores activos). Los trabajadores toman un `shared_ptr` del trabajo bajo el cerrojo. Un rezagado se queda con un trabajo agotado: no encuentra bloques, nunca llama a su función y no toca el reparto nuevo. `run()` espera solo a los trabajadores de su propio trabajo.

Contexto: apareció al probar la iluminación moderna (nivel 1, `iluminacion_motor.md`), cuyos pases añaden trabajo a las imágenes intercaladas y cambian los tiempos. El fallo es anterior y también podía darse sin ella.

## Bajones en el mapa y en un corredor: controlador de imágenes (08/11/2026, 20:58)

Perfil F8 `stack_profile_20261108_204003.txt` y `base_1794188045_pid18684/console.log` (pid 18684, 120 Hz, iluminación moderna activa). El mapa de esta vez tenía 5.271 dibujos (4.950 la noche anterior). Con una imagen por fotograma el trabajador de fotogramas usaba 0,26-0,32 del periodo; con dos, 0,60-0,72, con 22-44 de cada 60 fotogramas del juego tarde. El juego espera a que el trabajador selle cada fotograma (`AdvanceRetrace` → `aurora_wait_for_frame_worker_sealed`), así que ese retraso le quita fotogramas reales: 43-55 fotogramas sellados por segundo (delta de `sealed=`) mientras el contador marcaba ~80-100. (`prime-input-latency frames=` no sirve para esto: cuenta de menos.) La iluminación moderna no es la causa: 0,3 % del hilo decodificador, casi nada en el trabajador y `HookedPresent` en 2,7 % (la GPU no limita).

Tres fallos del controlador (`policy::step_images_per_frame`):

1. Una sonda que no veía desaparecer los retrasos restauraba dos imágenes aunque una sola ya costara 0,51, y quedaba inmune un minuto: ~1 minuto con 43-55 fotogramas reales (ventanas 63-69 y 108).
2. Crecer de 1 a 2 imágenes a 0,28-0,32 (predicción 0,56-0,64 < 0,65) fallaba siempre y se reintentaba cada 20-80 s, con caídas de 1-2 s a 30-45.
3. En un corredor, tras el mapa, un pico breve (0,49 con 7/60 tarde) bajó a 60 y la espera acumulada en el mapa lo dejó ~10 s a 60 con carga 0,15.

Corrección: la sonda solo restaura si la tasa anterior cabe (`carga × imágenes < 0,70`); un crecimiento que falla en sus dos primeras ventanas con carga ≥ 0,55 se recuerda con la carga de partida y no se repite en la misma escena hasta que la carga baje al 80 % o pase ~1 minuto; una espera ganada en una escena se olvida cuando la carga cae por debajo del 60 % de la medida con menos imágenes (medida en la ventana siguiente a una reducción). Pruebas: `RenderPolicyImageRate.AProbeDoesNotRestoreARateThatWouldNotFit`, `AGrowthThatFailsAtOnceIsNotRetriedInTheSameScene`, `AnOverloadRightAfterGrowingAlsoCountsAsAFailedGrowth`, `AClearlyLighterSceneForgetsTheWaitAndTheFailedGrowth`, `TheWaitAfterAReductionIsMeasuredAtTheLowerRate`; `test_graphics.ps1` completo en verde.

Efecto esperado: en ese mapa pesado, 60 estables con todos los fotogramas del juego en lugar de oscilar entre ~100 y 30-45; en mapas o zonas más ligeros sigue subiendo a 120. Queda pendiente el QA del usuario en el mapa (no hay grabación QA del mapa). Hacer caber dos imágenes en el mapa necesitaría abaratar el trabajador: Dawn `Finish`/`Submit` ~19 %, codificación de la imagen intercalada ~21 % y emparejamiento ~21 % de su tiempo.

### Segunda revisión (21:17-21:25): el juego más lento por carga externa

Con el controlador corregido el mapa ya no oscila, pero se quedaba en 52-56 fotogramas reales por segundo con una sola imagen (delta de `sealed=`). La noche anterior, con 2 imágenes, sellaba 59,4 y mostraba 120 con el mismo número de dibujos. El hilo del juego estaba ocupado ~90 % dibujando el mapa sin esperar a Aurora (esperas del trabajador 5 %, `fifo::sync` 4 %). Los hooks de iluminación moderna no aparecen en ese camino y sus pases apenas suman en el trabajador. La causa encontrada fue carga externa: tres copias de un vigilante de cuelgues de QA (`hang_watch.sh`, lanzado por una sesión de Claude a las 11:59-13:06) llevaban toda la tarde lanzando `ls`, `sed`, `tasklist`, `grep` y `date` cada 5 s, y Bitdefender analizaba cada proceso. Se veían en `[host-stall]` como `bash.exe`, `sed.exe`, `tasklist.exe`, `cygwin-console-helper.exe` y `bdservicehost.exe` junto a Chrome (ráfagas de ~0,9 s) y VS Code. Se cerraron a las 21:30. Pendiente: repetir el mapa sin ellos y comparar con la iluminación moderna activada y desactivada.
