# tour.qiuagency.com · Casa Maresol
Concepto de Qiu Agency: tour 3D de un apartamento **ficticio** frente a la bahía de Miami, hecho para ofrecer este servicio a anfitriones y operadores de alquiler vacacional. No se alquila y no tiene relación con Airbnb.

- `index.html`, `site.css`, `app.js`: el sitio. Sin librerías ni compilación; el visor 360° es WebGL propio.
- `pano/`: 5 espacios × 2 luces (`day`, `sunset`), en 4K y en versión ligera (`-s`) que carga primero.
- `img/`, `email/`: vistas sacadas de los mismos panoramas. `email/` lo usan los correos de Qiu OS.
- `fuente/`: el apartamento en Blender (Python, `pip install bpy`). `apto.py` modela y renderiza, `plano.py` hace el plano sin techo, `medios.sh` convierte todo a los archivos del sitio.

## Enlaces útiles
- `/?lang=es` o `/?lang=en` fija el idioma.
- `/#kitchen`, `/#bedroom`, `/#bathroom`, `/#terrace` abren el tour en ese espacio.

## Cambiar textos y tarifas
Los textos en inglés están en `index.html` y los de español al inicio de `app.js` (`ES`). Las tarifas de muestra están en `rate` y `CLEAN`.

## Publicación
GitHub Pages desde `main`. Dominio en `CNAME`; en GoDaddy, CNAME `tour` → `jesusrojasquero94-ctrl.github.io`.

Sitio desarrollado por Qiu Agency, de Qiu Capital Group C.A.
