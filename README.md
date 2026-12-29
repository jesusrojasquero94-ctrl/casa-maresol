# Casas conceptuales de Qiu Agency · tour.qiuagency.com

Diez propiedades ficticias de Miami que se recorren en 3D desde el navegador. Son la demostración del servicio de tours para anfitriones de alquiler vacacional. Ninguna es real ni tiene relación con Airbnb.

| Propiedad | Dirección |
| --- | --- |
| Casa Maresol | `/` |
| Villa Coralina | `/villa-coralina/` |
| Penthouse Ámbar | `/penthouse-ambar/` |
| Nocturna 41 | `/nocturna-41/` |
| Estudio Mural | `/estudio-mural/` |
| Suite Marea | `/suite-marea/` |
| Casa Mandarina | `/casa-mandarina/` |
| Casa Duna | `/casa-duna/` |
| Casa Kumo | `/casa-kumo/` |
| Casa Jazmín | `/casa-jazmin/` |
| Las diez juntas | `/homes/` |

Además hay una **propiedad real** en venta, reconstruida con las fotos de su aviso: **Isla Marina, Lechería** (`/isla-marina/`, MLS-LC-74471 en Qiu Estates y Qiu OS).

## Cómo funciona
- `motor/tour3d.js`: visor WebGL2 propio, sin librerías. Carga la geometría de la casa y le proyecta los panoramas renderizados en Blender. Así, parado en un punto se ve el render exacto y al caminar hay perspectiva real.
- `motor/sitio.js` y `motor/sitio.css`: portada con vuelo al hacer scroll, interfaz del tour, plano, comparación día/atardecer, fechas y pase privado.
- `sitio/datos.py`: nombre, textos en inglés y español, colores, tipografías y tarifas de muestra de cada propiedad.
- `sitio/construir.py`: arma cada sitio a partir de los renders.

## Cambiar un texto, un color o una tarifa
Edita `sitio/datos.py` y ejecuta `python3 sitio/construir.py x x --solo-html`. No necesita renders.

## Volver a renderizar
1. `fuente/kit.py` es la biblioteca (muros, materiales, muebles, vistas) y `fuente/casas.py` tiene las diez propiedades.
2. En la rama `render-prueba`, escribe en `fuente/trabajos.json` qué renderizar y súbelo: GitHub Actions lo hace en paralelo y deja las imágenes en ramas `r/...`.
3. `python3 fuente/malla.py casa carpeta` exporta la maqueta ligera.
4. `python3 sitio/construir.py carpeta_renders carpeta_mallas casa` arma el sitio.

## Acceso
El recorrido está abierto: cualquiera entra sin pase (`LIBRE = true` en `motor/sitio.js`). Para volver al enlace privado de un solo uso (`?v=...`), cambia `LIBRE` a `false`. Las funciones del pase siguen en Supabase (`qiu-agency/supabase/pases-tour.sql`).

## Enlaces
- `?en=cocina` abre el tour parado en ese ambiente (el botón Compartir arma este enlace).
- `?embed` muestra solo el recorrido, para incrustarlo en una ficha de Qiu Estates.

## Inmueble real de un asesor
Los asesores lo piden y lo pagan desde su panel de Qiu Estates (`qiu-apps/supabase/tour3d.sql`). Para armarlo: modela la propiedad en `fuente/casas.py`, agrega sus datos con `venta=dict(...)` en `sitio/datos.py` y su clave en `REALES`, renderiza y construye. Al terminar, pega la dirección en Qiu Estates → Recorridos 3D (equipo) y actívalo.
