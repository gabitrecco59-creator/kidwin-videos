# Cómo se produce cada episodio

1. `animN.py` dibuja cada cuadro en SVG (1080x1920, 30 fps). Los tiempos se atan a la narración generada en vidIQ (`RAW` = inicio de cada línea).
2. `audioN.py` sintetiza la música y los efectos (numpy/scipy), más bajos mientras hay voz.
3. `ANIM=animN python3 render.py A B nombre` renderiza el tramo de cuadros [A, B) con rsvg-convert + ffmpeg. Se renderiza en 4 tramos en paralelo y se unen con el demuxer concat.
4. El video sin voz se sube a `videos/` en este repo; su link `raw.githubusercontent.com` se importa en vidIQ.
5. `vidiq_compose` agrega la narración: voz A con `voiceover` y voz B con `music` (trimStart), para dejar una pausa de 2,5–3 s donde el chico contesta.
6. Se publica con Windsor.ai `upload_video` con `made_for_kids: true`, público, categoría 27 (Educación).
