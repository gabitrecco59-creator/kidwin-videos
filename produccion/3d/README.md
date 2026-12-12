# Motor 3D de El Valle de Wini

Render propio por *raymarching* de campos de distancia (SDF), en C, sin GPU. Gratis, corre en 2 núcleos.

- `r3d.c` — el renderizador. Lee una escena cuadro por cuadro (`.bin`) y escribe video crudo RGB.
  Compilar: `gcc -O3 -march=native -ffast-math -fopenmp -o r3d2 r3d.c -lm`
- `tl.py` — línea de tiempo: `Scene`, `Actor` (caminar, saltar, saludar, bailar, hablar, expresiones), `PropT`, cámaras.
- `sfx.py` — música y efectos sintetizados (marimba, campanitas, bajo, batería, boing, pop, "grititos" de cada personaje).
- `valley.py` — escenarios del valle, pelota con rebotes, salpicaduras, confeti, lluvia, corazones, objetos que siguen a un personaje.
- `produce.py` — arma cada segmento (render + títulos + audio) y el video largo con capítulos.
- `st_*.py` cuentos, `seg_*.py` canciones/juegos/intro/cierre. Cada uno tiene `build(aspect)` con cámaras para
  16:9 (`h`, tele) y 9:16 (`v`, Short), `audio(path)`, `DUR` y `TITLE`.

Elenco (tipo en `r3d.c`): 0 Wini, 1 Nubi, 2 Pipa (caracol), 3 Avellana (ardilla), 4 Abuelo Musgo (tortuga),
5 Chispa (luciérnaga), 6 Lola (conejita), 7 Tito (ranita), 8 Pío (pollito), 9 Dino (dragoncito).

Tiempos aproximados: 1,5 s por cuadro a 960x540 con 5 personajes. El largo se renderiza a 12 cuadros/s
(cada cuadro dura 2 en el video de 24) y los Shorts a 24 cuadros/s en 720x1280, escalados a 1080x1920.

Uso:
```
python3 produce.py seg st_pelota v 24            # Short vertical
python3 produce.py long largo01 seg_io_intro st_huevo st_pelota ... seg_io_outro
```
