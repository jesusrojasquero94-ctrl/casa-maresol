# tour.qiuagency.com · Casa Maresol
Concepto de Qiu Agency: tour 3D de un apartamento **ficticio** frente a la bahía de Miami, hecho para ofrecer este servicio a anfitriones y operadores de alquiler vacacional. No se alquila y no tiene relación con Airbnb.

- `index.html`, `site.css`, `app.js`: el sitio. Sin librerías ni compilación; el visor 360° es WebGL propio.
- `pano/`: 5 espacios × 2 luces (`day`, `sunset`), en 4K y en versión ligera (`-s`) que carga primero.
- `img/`, `email/`: vistas sacadas de los mismos panoramas. `email/` lo usan los correos de Qiu OS.
- `fuente/`: el apartamento en Blender (Python, `pip install bpy`). `apto.py` modela y renderiza, `plano.py` hace el plano sin techo, `medios.sh` convierte todo a los archivos del sitio.

## Acceso privado
La portada y la sala se ven sin pase. El recorrido completo se abre con un enlace `/?v=PASE`, que funciona **una sola vez** y dura 60 minutos. El pase se gasta al tocar el botón, no al cargar la página, para que no lo consuma un filtro de correo. Lo controla Supabase (`supabase/pases-tour.sql` en el repositorio `qiu-agency`). Los archivos de `pano/` son públicos: el pase protege la visita, no guarda secretos.

## Enlaces útiles
- `/?lang=es` o `/?lang=en` fija el idioma.
- `/#kitchen`, `/#bedroom`, `/#bathroom`, `/#terrace` abren el tour en ese espacio si la visita privada sigue abierta.

## Cambiar textos y tarifas
Los textos en inglés están en `index.html` y los de español al inicio de `app.js` (`ES`). Las tarifas de muestra están en `rate` y `CLEAN`. La oferta de Navidad ($799, regular $1,000) aparece en `index.html` (`offerA`, `offerB`, `waBtn`) y en `app.js`: cámbiala al terminar.

## Publicación
GitHub Pages desde `main`. Dominio en `CNAME`; en GoDaddy, CNAME `tour` → `jesusrojasquero94-ctrl.github.io`.

Sitio desarrollado por Qiu Agency, de Qiu Capital Group C.A.
