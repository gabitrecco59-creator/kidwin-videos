# Plan de publicación — kidwin-ai

## Desde el 12 dic 2026: todo en 3D
Pedido de Gabriel (12 dic, 02:21): pasar a 3D, muchos personajes distintos "hasta que alguno se haga viral",
y además un video largo para la tele de 8 a 10 minutos, horizontal, 1 por día.

- **18:00 todos los días:** Short 3D vertical (~45 s), cada día con otro protagonista y una historia con gancho en los primeros 2 s.
- **20:00 todos los días:** video largo 16:9 de 8–10 min para la tele (3–4 historias + canción con baile + intro y cierre fijos).
- Sin créditos de vidIQ: sin voz. Los personajes hablan con "grititos" sintetizados (sfx.voice).
- Motor 3D propio: `produccion/3d/` (r3d.c + tl.py + sfx.py). Ver `produccion/3d/README.md`.
- Elenco 3D: Wini, Nubi, Pipa, Avellana (ardilla), Abuelo Musgo, Chispa, Lola (conejita), Tito (ranita), Pío (pollito), Dino (dragoncito).
- Subidas: Windsor 1/día (se renueva 05:00 ART) + vidIQ 3/día (se renueva 05:00 ART). Short por Windsor o vidIQ, largo por vidIQ.

# Calendario de publicación — kidwin-ai (El Valle de Wini)

Decisión del dueño del canal (6 dic 2026): **un episodio por día, publicado a las 18:00 (hora Argentina)**.
**Desde el 9 dic: el dueño pidió no gastar más créditos de vidIQ → todos los episodios van SIN voz (musicales).** (Antes: voz en 1 de cada 3.)
Cupos diarios de subida: Windsor 1 por día (plan de prueba, marca made_for_kids) + vidIQ 3 por día (el canal está configurado como creado para niños).
Créditos de vidIQ: 97 el 6 dic, ~70 el 7 dic; se renuevan a 150 el 4 ene 2027.

Cada día, a las 13:00: producir el episodio, subirlo a `videos/`, y programarlo con Windsor
(`upload_video`, `made_for_kids: true`, `privacy_status: private`, `publish_at` 18:00 -03:00, categoría 27).
Si Windsor no tiene cupo, usar vidIQ (`vidiq_social_post_draft_create` + `vidiq_social_post_publish`, público; el canal está configurado como "creado para niños").

| Fecha | Ep | Título | Voz | Estado |
| --- | --- | --- | --- | --- |
| 4 dic | 1 | Wini y la semilla | No | Publicado (jj7ZRpwWWoQ) |
| 4 dic | 2 | Nubi y la hoja perdida | Sí | Publicado (YIrfrM9mKmM) |
| 5 dic | 3 | ¿Cuántas hojas tiene el árbol? | Sí | Publicado (TI-XDQHGxYQ) |
| 6 dic | 4 | El arroyo que canta | No | Publicado (Sw659KvRYiI) |
| 7 dic | 5 | La bufanda perdida del Abuelo Musgo | Sí | Publicado (t3RbUAnUipk) |
| 8 dic | 6 | Hojas rojas, amarillas y marrones (colores) | No | Publicado (ZbZYN4SenKg) |
| 9 dic | 7 | Wini no quiere dormir (rutina de la noche) | No | Publicado 18:00 (aVSG1O1KzV4) |
| 9 dic | 8 | Nubi se pone gris (respirar) | No | Publicado (RrN7q2F26jY) |
| 9 dic | 9 | ¿Cuántas estrellas hay? (contar 1-5) | No | Publicado (MqacjjWajOQ) |
| 9 dic | 10 | Formas en las nubes | No | Publicado (62p4rqf9mIQ) |
| 10 dic | 11 | La ardilla que guardaba nueces (compartir) | No | Publicado (QDQKIVm0ksc) |
| 11 dic | 12 | Charcos para saltar (lluvia, música) | No | Publicado 18:00 (pj-AmGIQ7ow) |
| 12 dic | 13 | ¿Qué hay en el huevo? (3D, nace Dino) | No | Programado 18:00 por Windsor (celMfoprAKc) |
| 13 dic | 14 | La pelota saltarina (3D, Tito) | No | Programado 18:00 por vidIQ (zRxHFeTUYQE) |
| 14 dic | 15 | Nubi está triste (3D, Nubi) | No | Programado 18:00 por Windsor (JOteHR7nw28) |
| 15 dic | 16 | La zanahoria gigante (3D, Lola) | No | Programado 18:00 por vidIQ (znmsWe3xYtY) |
| 16 dic | 17 | ¡Está nevando! (3D, Wini) | No | Programado 18:00 por vidIQ (0w8yGupvgXk) |
| 17 dic | 18 | Las hojas de colores (3D, Pipa) | No | Programado 18:00 por vidIQ (HCAzCHUsmXU) |
| 18 dic | 19 | Chispa enciende las estrellas (3D, Chispa, contar 1-10) | No | Programado 18:00 por vidIQ (Uh4kd41I5SA) |
| 19 dic | 20 | Avellana cuenta nueces (3D, Avellana, contar 1-5 y compartir) | No | Programado 18:00 por vidIQ (1TlmWcDu1ts) |
| 20 dic | 21 | ¡A saltar en los charcos! (3D, Tito, contar 1-3, arcoíris) | No | Programado 18:00 por vidIQ (eJsJY9o_ZKQ) |
| 21 dic | 22 | Wini y la luna (3D, Wini, torre de amigos) | No | Programado 18:00 por vidIQ (M2MTNnqS41I) |
| 22 dic | 23 | Las flores de Pipa (3D, Pipa, colores y contar 1-5) | No | Programado 18:00 por vidIQ (IqK9K-qcLVI) |
| 23 dic | 24 | La Navidad del valle (3D, todos, arbolito y regalos) | No | Programado 18:00 por vidIQ (SY616FVL4xI) |
| 24 dic | 25 | El muñeco de nieve de Dino (3D, Dino, Nochebuena) | No | Programado 18:00 por vidIQ (ODMiEuydbfY) |
| 25 dic | 26 | Las campanitas (3D, Abuelo Musgo y Dino, Navidad) | No | Programado 18:00 por vidIQ (dnaHfJR77Qg) |
| 26 dic | 27 | El regalo de Pipa (3D, Pipa) | No | Programado 18:00 por vidIQ (jTwh1zlsDr0) |
| 27 dic | 28 | ¿Dónde está Chispa? (3D, Chispa) | No | Programado 18:00 por vidIQ (f_heinEmbfk) |
| 28 dic | 29 | La torre de bloques (3D, Dino) | No | Programado 18:00 por vidIQ (fYQdVd2gDQo) |
| 29 dic | 30 | El paraguas de Lola (3D, Lola) | No | Programado 18:00 por vidIQ (o1d092tXG6k) |
| 30 dic | 31 | El tesoro escondido (3D, Wini y el mapa) | No | Programado 18:00 por vidIQ (ockrF44u3fU) |
| 31 dic | 32 | La fiesta de fin de año (3D, todos, cuenta regresiva y fuegos) | No | Programado 18:00 por vidIQ (6SJQYIL5x1k) |
| 1 ene | 33 | Los sombreros de fiesta (3D, Avellana) | No | Programado 18:00 por vidIQ (WN7oXHPo3hw) |
| 2 ene | 34 | El baño de Dino (3D, Dino) | No | Programado 18:00 por vidIQ (vfxgNebQnrk) |
| 3 ene | 35 | ¡Shh! El abuelo duerme (3D, Abuelo Musgo) | No | Programado 18:00 por vidIQ (OrVEOejXqRk) |

### Videos largos 3D (20:00)
| Fecha | Video | Estado |
| --- | --- | --- |
| 13 dic | Largo #1 (8:33): intro, huevo, pelota, ¿Quién es?, Nubi, ¡A bailar!, globos, cumple de Pío, buenas noches, cierre | Programado 20:00 por vidIQ (FhC0ii5ihl4) |
| 29 dic | Largo #17 (8:34, sin intro): nuevos El tesoro escondido y Dino se lava los dientes + repetidos (hojas, ¿quién es?, zanahoria, castillo de arena, barrilete, siesta) | Programado 20:00 por vidIQ (Y5zlMEPYogQ) |
| 30 dic | Largo #18 (8:28, sin intro): nuevos Los lunares de Pipa y Un día en el valle + repetidos (arcoíris, carrera, picnic, tren, ¡Sorpresa, Pío!, ¿Dónde está Chispa?) | Programado 20:00 por vidIQ (Nwwfc0bas3E) |
| 31 dic | Largo #19 especial de Año Nuevo (8:32, sin intro): nuevos Los sombreros de fiesta, Grande y chiquito y La fiesta de fin de año + repetidos (flores, Nubi está triste, galletitas, charcos, Wini y la luna) | Programado 20:00 por vidIQ (ZbebEg_ojUE) |
| 1 ene | Largo #20 (8:14, sin intro): nuevos ¡Somos 10! y El baño de Dino + repetidos (volar, escondidas, orquesta, huevo, barquito, estrellas) | Programado 20:00 por vidIQ (5KNmATLB-Jc) |
| 2 ene | Largo #21 (8:30, sin intro): nuevos El jardín de Lola y ¡Shh! El abuelo duerme + repetidos (torre, regata, pelota, nueces, playa, barrilete) | Programado 20:00 por vidIQ (wuNLi2U7KGk) |
| 3 ene | Largo #22 (8:30, sin intro): nuevos Dino tiene hipo y ¿De qué color es? + repetidos (tesoro, zanahoria, dientes, ¡Sorpresa, Pío!, lunares, un día en el valle) | Programado 20:00 por vidIQ (iPfBHjuBEi8) |
| 28 dic | Largo #16 (8:14, sin intro): nuevos El paraguas de Lola y La carrera de barquitos + repetidos (regalo arreglado, burbujas, huevo, pelota, nueces, estrellas) | Programado 20:00 por vidIQ (Ygl-pbbkWmw) |
| 27 dic | Largo #15 (8:32, sin intro): nuevos La torre de bloques y El circo del valle + repetidos (volar, escondidas, nieve, barquito, orquesta, buenas noches) | Programado 20:00 por vidIQ (rNPy9pxpv7o) |
| 26 dic | Largo #14 (8:28, sin intro): nuevos Nubi y el arcoíris y ¿Dónde está Chispa? + repetidos (carrera, picnic, tren, charcos, ¡Sorpresa, Pío!, luna) | Programado 20:00 por vidIQ (7s6M-YCDqFg) |
| 25 dic | Largo #13 de Navidad (8:30, sin intro): nuevos El regalo de Pipa y La orquesta del valle + repetidos (galletitas, Navidad del valle, barrilete, castillo de arena, flores, siesta) | Programado 20:00 por vidIQ (g-q6juPYKgk) |
| 24 dic | Largo #12 de Nochebuena (8:34, sin intro): nuevos Las campanitas y Las galletitas de Avellana + La Navidad del valle y repetidos (estrellas, burbujas, zanahoria, nueces, noche) | Programado 20:00 por vidIQ (hBKHo5KkpEY); título y descripción con línea de IA corregidos con Windsor (gratis) |
| 23 dic | Largo #11 (8:36, sin intro): nuevos El barquito de Tito y El muñeco de nieve de Dino + La Navidad del valle y repetidos (hojas, ¿Quién es?, carrera, siesta, noche) | Programado 20:00 por vidIQ (ddhGDkUJUpk) |
| 22 dic | Largo #10 (8:32, sin intro): nuevos La Navidad del valle y El picnic de Lola + repetidos (nieve, cumple, tren, luna, escondidas, noche) | Programado 20:00 por vidIQ (r_wJGz16aQU) |
| 21 dic | Largo #9 (8:34, sin intro): nuevos El barrilete de Pío y Las flores de Pipa + repetidos (playa, charcos, nueces, estrellas, Dino quiere volar, noche) | Programado 20:00 por vidIQ (p5-ncbIVPkU) |
| 20 dic | Largo #8 (8:32): nuevos Wini y la luna y ¡A las escondidas! (rehecho) + repetidos (burbujas, pelota, huevo, carrera, ¿Quién es?, siesta) | Programado 20:00 por vidIQ (mqr3Wn1s14w) |
| 19 dic | Largo #7 (8:46): nuevos El castillo de arena y ¡A saltar en los charcos! + repetidos (nieve, hojas, cumple, Nubi, tren, zanahoria) | Programado 20:00 por vidIQ (uvl8HtrOm84) |
| 18 dic | Largo #6 (8:52): nuevos Avellana cuenta nueces y ¡Shh! El Abuelo duerme + repetidos (pelota, estrellas, Dino quiere volar, ¿Quién es?, carrera, noche) | Programado 20:00 por vidIQ (pT6swDLygBc) |
| 17 dic | Largo #5 (8:29): nuevos El tren de los amigos y Las burbujas de Tito + repetidos (huevo, Nubi, baile, globos, zanahoria, noche) | Programado 20:00 por vidIQ (upooKgMxJzI) |
| 16 dic | Largo #4 (9:07): nuevos Las hojas de colores y Chispa enciende las estrellas + repetidos (zanahoria, ¿Quién es?, baile, cumple, carrera, noche) | Programado 20:00 por vidIQ (PlKnka5uWA8) |
| 15 dic | Largo #3 (8:43): nuevos La zanahoria gigante y ¡Está nevando! + repetidos (pelota, baile, Nubi, globos, Dino quiere volar, noche) | Programado 20:00 por vidIQ (ETgTYisyy00) |
| 14 dic | Largo #2 (8:29): nuevos Dino quiere volar y La gran carrera + repetidos (huevo, baile, ¿Quién es?, cumple, globos, noche) | Programado 20:00 por vidIQ (bBJaVyaqv4g) |

## Videos largos (16:9, para la tele)
| Fecha | Video | Duración | Estado |
| --- | --- | --- | --- |
| 12 dic | Cuentos tranquilos para dormir (eps 1, 6, 11, 12, 8, 10, 4, 9, 7) | 7:02 | Programado 20:00 por vidIQ (8HPCBR3EUVY) |

Se arma con `produccion/tv/` (placas de intro/cierre en `cards.py`, `seg.sh` pasa cada episodio vertical a 1920x1080 con fondo desenfocado, `list.txt` es el orden). Capítulos en la descripción, cada uno de 10 s o más.
Idea para más adelante: una recopilación por semana con los episodios nuevos, siempre a la noche.

## Revisión semanal (14 dic)
- Datos (Windsor, YouTube Analytics con 2-3 días de demora): ~31 vistas en total en todos los videos, 0 me gusta, 0 suscriptores.
  En 14 días: 13 vistas desde la página del canal, 3 desde el feed de Shorts, 2 de búsqueda, 1 de un link externo.
- Ningún video pasó las 100 vistas: la retención (44-66 %) sale de 1 a 6 vistas, no sirve para decidir.
- Con voz vs sin voz: los 3 con voz tienen 4-5 vistas cada uno y los sin voz 0-2, pero los con voz son más viejos. No alcanza para concluir; seguimos sin voz (no hay créditos).
- El problema hoy es que nadie encuentra los videos, no la calidad.

### Cambios desde el 14 dic
1. **Un video extra por día sin costo:** subir cada día (en la tanda de las 13:00) un cuento suelto horizontal (~1 min, ya renderizado en out/st_*_h.mp4), público, con título de búsqueda. Subidos: La gran carrera (14 dic, cd2QRxCEiXc), Dino quiere volar (15 dic, x-4qyyfC-mc), ¡Está nevando! (16 dic, nG7QFL0nO1s), ¡Sorpresa, Pío! (17 dic, CBhXxb24WZA), Buenas noches valle (18 dic, b5P-O6PKSNg), El tren de los amigos (19 dic, Cyj5SOiTjpo), Las burbujas de Tito (20 dic, afrIg8TaQZ4), La zanahoria gigante (21 dic, NuOckLRosmw), La Navidad del valle (22 dic, DsqZvKtlEr8), Las campanitas (23 dic, cCnX5VZ0M6Q), Las galletitas de Avellana (24 dic, OeHyG8tHHsE), El regalo de Pipa (25 dic, NuKoddKD-RY, re-renderizado con la tapa arreglada), Nubi y el arcoíris (26 dic, o7ZMzpKDCNI), ¿Dónde está Chispa? (27 dic, QmhJwQbrtkk), La torre de bloques (28 dic, 9i0_jLXzHIg), El circo del valle (29 dic, n06wtQF02CQ), El paraguas de Lola (30 dic, Ln0Xw4bp3e8), La fiesta de fin de año (31 dic, 9Zgd_3yIH5A), Los lunares de Pipa (1 ene, Eyhmt66zey0). Siguiente: 2 ene Un día en el valle, 3 ene La carrera de barquitos (st_regata), 4 ene La orquesta del valle, 5 ene Los sombreros de fiesta, 6 ene Grande y chiquito, 7 ene ¡Somos 10!, 8 ene El baño de Dino.
2. **Títulos con las palabras que buscan los padres al principio:** "Dibujos animados para niños", "Cuentos infantiles", "Canciones infantiles", "para dormir", y el nombre del cuento después. Ej.: "Cuento infantil en 3D: La gran carrera 🐢🐸 | Dibujos animados para niños".
3. **Listas de reproducción** (las usa la tele para seguir reproduciendo): pedirle a Gabriel que cree en YouTube Studio "Cuentos en 3D" y "Videos largos para la tele"; después las lleno con Windsor (youtube_add_video_to_playlist).
- Sigue pendiente de Gabriel: compartir los links en grupos de WhatsApp/Facebook y verificar el teléfono del canal (habilita miniaturas propias).

## Cómo se arma cada día (3D)
- Cuentos listos con cámaras 16:9 y 9:16: st_huevo, st_pelota, st_nubi, st_cumple, st_noche, st_volar, st_carrera, st_escondite (este último necesita revisar cámaras).
- Nuevos (16 dic): st_siesta (¡Shh! El Abuelo duerme, protagonista Abuelo Musgo) y st_nueces (Avellana cuenta nueces, contar 1-5 y compartir). Arreglada la cola de Avellana en r3d.c (estaba separada del cuerpo).
- Nuevos (17 dic): st_playa (El castillo de arena, Lola; env beach con mar) y st_charcos (¡A saltar en los charcos!, Tito; lluvia y arcoíris). Props nuevos en r3d.c: 'castle' (castillo de arena) y 'wave' (ola); 'rock' con p1=1 usa el color dado. produce.py ahora muestra los números (1, 2, 3...) también en los Shorts.
- Nuevos (18 dic): st_luna (Wini y la luna: torre de amigos y la luna en el charco; prop nuevo 'moonref' = reflejo de la luna) y st_escondite rehecho (ahora se esconden DETRÁS de los arbustos y la piedra, asoman orejas; Abuelo Musgo a la derecha). tl.py: las acciones aceptan 'dx'/'dz' para desplazar personajes.
- Nuevos (19 dic): st_barrilete (El barrilete de Pío: viento, el barrilete queda en un árbol y Dino lo rescata; props 'kite' e hilo de 'dot') y st_flores (Las flores de Pipa: semillas, Nubi riega, 5 flores de colores con número y nombre del color).
- Nuevos (20 dic): st_navidad (La Navidad del valle: pino con bolitas 1-4, Dino pone la estrella, luces, regalos del Abuelo Musgo) y st_picnic (El picnic de Lola: manzana, zanahoria, nueces, pastel; esperan a Pipa). Props nuevos: 'pine' (pino) y 'blanket' (mantel a cuadros); 'ball' con p2=1 es una bolita lisa brillante.
- Nuevos (21 dic): st_barquito (El barquito de Tito: soplan 1-2-3, Pipa se sube, Dino aletea; la escena está corrida a x+4.5, z-1.5 porque ahí el piso es plano para la laguna) y st_muneco (El muñeco de nieve de Dino: se derrite con el sol, Nubi hace nevar). Prop nuevo 'boat' (barquito con vela). V.rain acepta kind='flake' para nieve.
- Nuevos (22 dic, Nochebuena): st_campanas (Las campanitas: 5 campanitas de colores en una guirnalda entre dos pinitos, do-re-mi-fa-sol; Dino no tiene, el Abuelo Musgo le trae una campana dorada grande en el caparazón y tocan una canción juntos) y st_galletitas (Las galletitas de Avellana: pone 5 en el mantel, Dino se come una, ella cuenta 1-4 y ¿y la otra?, Dino tiene migas, pide perdón y trae una galletita gigante para compartir). Props nuevos: 'bell' (campana; p1 = balanceo) y 'cookie' (galletita con chispas).
- Nuevos (23 dic, Navidad): st_regalo (El regalo de Pipa: Pipa trae un regalo enorme, los amigos adivinan pelota/zanahoria/flor/manzana/nuez con globitos de pensamiento, 3-2-1 y salen 6 globos de colores, uno para cada uno) y st_orquesta (La orquesta del valle: Wini dirige; entran tambor de Tito, maracas de Avellana, campanita de Lola, silbato de Pío; Dino toca un tambor gigante muy fuerte, aprende despacito y terminan todos juntos). Prop nuevo: 'drum' (tambor; p1 = golpe).
- Nuevos (24 dic): st_arcoiris (Nubi y el arcoíris: lluvia suave, sale el sol y el arcoíris; cada amigo levanta algo de un color, 1 rojo a 6 violeta, y se ponen en fila) y st_chispa (¿Dónde está Chispa?: de noche, Wini cuenta 1-2-3, buscan detrás de arbusto, piedra (¡Pipa durmiendo!) y otro arbusto; una luz se asoma de una flor gigante; llegan 5 luciérnagas).
## Revisión semanal (26 dic) — vistas de los últimos 7 días (19 al 25 dic, los últimos días pueden faltar)
- Total 71 vistas (~10 por día, algo menos que la semana anterior; fiestas y datos atrasados). 0 suscriptores nuevos.
- Lo mejor fue lo navideño: cuento suelto "La Navidad del valle" 16 vistas y 41% de retención; el Short de Navidad (ep24) 8 vistas, el mejor Short hasta ahora (los demás 0-2).
- Cuentos sueltos 16:9: ~30 vistas en total, siguen trayendo más vistas. Largos: ~26 vistas pero casi todo el tiempo de visualización (36 de 43 min; 23-29% de retención en los largos 10 y 11).
- Conclusión: seguir con cuento suelto diario y largo diario; los temas de fecha especial funcionan, así que preparar Año Nuevo (cuenta regresiva 5-4-3-2-1 con fuegos de colores) para subir el 30 y 31 como cuento suelto, Short y dentro del largo. Los Shorts comunes casi no suman: se sigue esperando la respuesta de Gabriel sobre cambiarlos por un segundo cuento suelto.

- Nuevos (1 ene): st_hipo (Dino tiene hipo: prueban 1 agua de Nubi, 2 el susto ¡Bu! de Tito, 3 aguantar el aire; al final Pío le hace cosquillas y se va el hipo) y st_colores (¿De qué color es?: juego de adivinar con Wini y Pipa: manzana roja, estrella amarilla, pelota azul, sombrero verde, zanahoria naranja, flor violeta; pausa para que los chicos contesten).
- Nuevos (31 dic): st_shh (¡Shh! El abuelo duerme: Tito saltando, Dino pisando fuerte y Pío con tambor... ¡shh!; juegan despacito, Pío estornuda, Musgo se despierta y toca el tambor) y st_jardin (El jardín de Lola: 5 semillas, Nubi riega, crecen flores roja, amarilla, azul, rosa y violeta, la violeta se vuelve gigante).
- Nuevos (30 dic): st_somos10 (¡Somos 10!: llegan de a uno y contamos del 1 al 10 a los 10 personajes, foto y baile) y st_banio (El baño de Dino: charco de barro, 5 manchas, burbujas de Wini, ducha de Nubi con cuenta 5-4-3-2-1 ¡limpio!, otro splash, lluvia para todos y arcoíris). r3d.c: puddle y drop con p2=1 usan M_PROP (barro del color col).
- Nuevos (29 dic): st_sombreros (Los sombreros de fiesta: del baúl de Avellana salen 1 rojo Wini, 2 azul Lola, 3 amarillo Tito, 4 verde Pío, 5 rosa Dino y 6 dorado para Avellana; baile y el viento se lleva el de Pío) y st_opuestos (Grande y chiquito: grande/chiquito Dino y Pío, arriba/abajo Lola, rápido/lento Tito y Musgo, fuerte/suave Wini con el tambor). Prop nuevo 'hat' (43) en r3d.c: gorro de fiesta con rayas, pompón y ala; p1 = inclinación; se pone con rot del personaje.
- st_anionuevo_h.mp4 ya pre-renderizado el 28 dic (listo para el largo #19 y el cuento suelto del 31).
- Nuevos (28 dic): st_lunares (Los lunares de Pipa: se mira en el charco y se ve simple; le pintan lunares 1 rojo, 2 amarillo, 3 azul, 4 verde, 5 rosa y Dino una estrella; desfile) y st_undia (Un día en el valle: 1 la mañana desayuno, 2 el mediodía pelota, 3 la tarde merienda y atardecer, 4 la noche luna, Chispa y a dormir; el cielo cambia solo).
- Nuevos (27 dic): st_tesoro (El tesoro escondido: el Abuelo le da un mapa a Wini; pistas 1 árbol, 2 piedra, 3 arbusto; Dino cava, sale un cofre, 3-2-1 y galletitas para todos) y st_dientes (Dino se lava los dientes: de noche no quiere; Lola y Wini muestran 1 arriba, 2 abajo... 5 brillan; cepillo gigante para Dino con muchas burbujas; a dormir). Props nuevos: 'map' (mapa con X), 'chest' (cofre; p1 = tapa), 'brush' (cepillo; p1 = giro).
- Listo para el 31 dic: st_anionuevo (La fiesta de fin de año: globos, luces y torta; bailan; el Abuelo avisa; 5-4-3-2-1; fuegos de colores; abrazos y fiesta). Usarlo en la corrida del 29: Short ep32 (31 dic 18:00), dentro del largo del 31 y cuento suelto el 31.
- Nuevos (26 dic): st_paraguas (El paraguas de Lola: llueve, entran bajo el paraguas Lola 1, Pío 2, Tito 3, Avellana 4; Wini no entra, el paraguas crece y entran los 5; sale el sol y saltan en los charcos) y st_regata (La carrera de barquitos: 3-2-1, soplan Tito, Pío y Avellana, el de Pío da vueltas, Dino sopla fuerte y llegan los tres juntos: empate; una estrella para cada uno, 1 a 4). Prop nuevo: 'umbrella' (paraguas a rayas; origen en el mango).
- Nuevos (25 dic): st_torre (La torre de bloques: Tito y Pío apilan 1 a 5 bloques, Dino estornuda y se cae, la arman todos de nuevo con una estrella arriba y Dino aprende a estornudar en el brazo) y st_circo (El circo del valle: Wini presenta; Tito hace malabares con 1-2-3 pelotas, Lola salta 3 tambores y a Dino, torre Dino-Tito-Pío). Prop nuevo: 'block' (bloque con marco blanco; p1 = giro al caer).
- Arreglado (24 dic): la tapa del regalo ('gift') estaba corrida 0.66 a la izquierda y abría para abajo; ahora queda arriba de la caja y abre para arriba. Los videos ya subidos con regalos (La Navidad del valle, El regalo de Pipa en el largo #13) tienen la tapa corrida.
- OJO: el Short vertical de Las campanitas (noche, 7 personajes) tardó ~100 min; no renderizar imágenes sueltas en paralelo con un Short porque lo frena.
- OJO: máximo 64 props visibles a la vez (tl.py MAXP); si hay más, los que se mueven (dyn) desaparecen. Contar con `max(sum(visible) ...)` antes de renderizar.
- OJO: el piso del valle tiene pendiente (más alto a la derecha); una laguna grande (puddle con escala > 1.5) se entierra cerca de x=0. Usar la zona x≈4.5, z≈-1.5.
- Próximos protagonistas que faltan como Short: Tito barquito (st_barquito), Dino muñeco de nieve (st_muneco), Abuelo Musgo (st_siesta), Lola en la playa (st_playa), Pío con el barrilete (st_barrilete), Lola picnic (st_picnic), Avellana escondidas (st_escondite). Los Shorts tardan ~60 min: revisar cámaras 9:16 con imágenes sueltas antes (planos más cerrados que en 16:9).
- Juegos/canción/fijos: st_quien, seg_baile, seg_contar, seg_io (intro y cierre; ya renderizados, se reutilizan).
- Short del día: `python3 produce.py seg <cuento> v 24` (~1 h de render). Largo: `python3 produce.py long largoNN seg_io_intro ... seg_io_outro` (los segmentos ya hechos se reutilizan; cada cuento nuevo ~10-15 min de render a 12 cuadros/s).
- Revisar siempre unas imágenes sueltas antes del render completo.

## Notas de producción
- `chars.py` tiene a Wini, el Abuelo Musgo y la bufanda como funciones reutilizables; usarlo en los episodios nuevos.
- Revisión de estadísticas: lunes 14 dic (Windsor, gratis). Al 7 dic: 1–3 vistas por video, 0 suscriptores (demasiado pronto).
- vidIQ a veces tarda ~20-25 min en pasar de 'submitted' a 'completed': esperar y volver a mirar, no volver a subir.


## Revisión semanal (19 dic)
- Vistas por día subiendo: 1-7 hasta el 10 dic, 11, 11 y 17 el 14-16 dic (Analytics tiene 2-3 días de atraso).
- Fuentes últimos 7 días: videos relacionados 38, canal 5, búsqueda 4, suscripciones 1, enlace externo 1. YouTube empezó a recomendar los videos al lado de otros.
- Lo que más vio la gente: largo #3 (zanahoria + nieve) 19, cuento suelto ¡Sorpresa, Pío! 18 (en 2 días), cuento suelto La gran carrera 14, largo #5 9. Los Shorts 3D: 0 o 1 vista cada uno.
- Retención baja (5-11% del video): con videos de 8 min la gente se va a los ~30 s. La intro de 16 s no ayuda.
- 0 suscriptores, 0 me gusta todavía.
- Cambios: (1) desde el largo #9 sin intro, arranca directo con el cuento nuevo; (2) seguir con un cuento suelto 16:9 por día, que es lo que mejor anda; (3) los Shorts se siguen haciendo porque lo pidió Gabriel, pero hay que avisarle que no están trayendo vistas.

- OJO (29 dic): el Short vertical de Año Nuevo (noche + fuegos) tardó 2 h 37 min; título de YouTube máximo 100 caracteres (vidIQ lo rechaza si es más largo).
