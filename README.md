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

## Pase privado
El recorrido a pie se abre con un enlace `?v=...` de un solo uso. Las funciones están en Supabase (`qiu-agency/supabase/pases-tour.sql`). Los pases nunca se guardan en este repositorio. Un mismo pase abre cualquiera de las diez propiedades.
