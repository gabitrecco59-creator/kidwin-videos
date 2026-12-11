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
| 11 dic | 12 | Charcos para saltar (lluvia, música) | No | Programado 18:00 (pj-AmGIQ7ow) |
| 12 dic | 13 | La fiesta de la cosecha (repaso) | No | Pendiente |
| 13 dic | 14 | El primer copo (la nieve) | No | Pendiente |

## Notas de producción
- `chars.py` tiene a Wini, el Abuelo Musgo y la bufanda como funciones reutilizables; usarlo en los episodios nuevos.
- Revisión de estadísticas: lunes 14 dic (Windsor, gratis). Al 7 dic: 1–3 vistas por video, 0 suscriptores (demasiado pronto).
