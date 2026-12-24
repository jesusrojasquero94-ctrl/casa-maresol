#!/bin/bash
cd "$(dirname "$0")"; mkdir -p ../final
[ -s ../final/maqueta.png ] || python3 plano.py
r(){ [ -s ../final/$1-$2.png ] || python3 apto.py --escena $1 --luz $2 --ancho 4096 --muestras $3 --umbral .035 --exposicion $4 --salida ../final/@-$2.png; }
r sala dia 11 .7; r terraza dia 11 .2; r cuarto dia 11 .75; r cocina dia 11 .7; r bano dia 11 .65
r terraza noche 12 .85; r sala noche 12 .85; r cuarto noche 12 .9; r cocina noche 12 .85; r bano noche 12 .7
echo TODO_LISTO
