#!/bin/bash
# Convierte los renders en los archivos del sitio. Uso: medios.sh carpeta_de_panoramas
S=$1; W=/home/claude/web; F=/home/claude/tour/final; q="ffmpeg -y -loglevel error"
declare -A N=([sala]=living [cocina]=kitchen [cuarto]=bedroom [bano]=bathroom [terraza]=terrace)
declare -A T=([dia]=day [noche]=sunset)
for r in "${!N[@]}"; do for l in dia noche; do i=$S/$r-$l.png; [ -s $i ] || { echo "falta $r-$l"; continue; }; o=$W/pano/${N[$r]}-${T[$l]}
  $q -i $i -c:v libwebp -quality 84 -compression_level 5 $o.webp; $q -i $i -vf scale=1280:-1:flags=lanczos -c:v libwebp -quality 72 $o-s.webp; done; done
still(){ # espacio luz yaw pitch hfov ancho alto salida calidad
  local i=$S/$1-$2.png; [ -s $i ] || return; local v=$(python3 -c "import math;print(2*math.degrees(math.atan(math.tan(math.radians($5/2))*$7/$6)))")
  $q -i $i -vf "v360=e:flat:yaw=$3:pitch=$4:h_fov=$5:v_fov=$v:w=$6:h=$7:interp=lanczos" ${10} $8; }
still sala dia 32 -9 88 1280 860 $W/img/living.webp 84
still cocina dia -146 -9 86 1280 860 $W/img/kitchen.webp 84
still cuarto dia 66 -8 84 1280 860 $W/img/bedroom.webp 84
still bano dia -154 -8 88 1280 860 $W/img/bathroom.webp 84
still cuarto dia 58 -10 66 1000 1250 $W/img/bedroom-tall.webp 84
still terraza dia -4 -6 98 2000 1125 $W/img/terrace-day.webp 84
still terraza noche -4 -6 98 2000 1125 $W/img/terrace-sunset.webp 84
still sala dia 28 -7 92 1200 630 $W/img/share.jpg 0 "-q:v 3"
still sala dia 28 -8 88 1200 750 $W/email/living-day.jpg 0 "-q:v 4"
still terraza noche -4 -5 92 1200 750 $W/email/terrace-sunset.jpg 0 "-q:v 4"
still cuarto dia 64 -8 84 1200 750 $W/email/bedroom-day.jpg 0 "-q:v 4"
$q -i $F/planta.png -c:v libwebp -quality 86 $W/img/plan.webp
