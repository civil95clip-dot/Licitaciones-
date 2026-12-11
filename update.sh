#!/bin/bash
# Actualización incremental: descarga páginas nuevas de los feeds PLACSP hasta la última marca procesada,
# fusiona en state/all.json y regenera app/data.json.
set -u
B=$(cd "$(dirname "$0")/.." && pwd)
S=$B/scripts; ST=$B/state
W=$(mktemp -d /tmp/lic_upd.XXXX)
LAST=$(cat $ST/last_seen.txt 2>/dev/null || echo "2026-12-11T00:00")
NEWEST=""
for feed in "sindicacion_643/licitacionesPerfilesContratanteCompleto3.atom" "sindicacion_1044/PlataformasAgregadasSinMenores.atom"; do
  dir=$W/$(dirname $feed); mkdir -p $dir
  url="https://contrataciondelsectorpublico.gob.es/sindicacion/$feed"; n=0
  while [ -n "$url" ] && [ $n -lt 12 ]; do
    n=$((n+1)); f=$dir/p$n.atom
    for i in 1 2 3 4; do curl -sS --max-time 300 -o $f "$url" && grep -q '</feed>' $f && break; sleep 5; done
    grep -q '</feed>' $f || { echo "ERROR descarga $feed p$n"; rm -f $f; break; }
    first=$(grep -o '<updated>[^<]*</updated>' $f | sed -n '2p' | sed 's/<[^>]*>//g')
    [ $n -eq 1 ] && [[ "$first" > "$NEWEST" ]] && NEWEST=$first
    last=$(grep -o '<updated>[^<]*</updated>' $f | tail -1 | sed 's/<[^>]*>//g')
    echo "$feed p$n hasta $last"
    [[ "${last:0:16}" < "$LAST" ]] && break
    url=$(grep -o '<link href="[^"]*" rel="next"/>' $f | sed 's/<link href="//;s/" rel.*//;s#contrataciondelestado.es#contrataciondelsectorpublico.gob.es#')
  done
done
ls $W/*/p*.atom >/dev/null 2>&1 && python3 -I $S/parse.py $ST/all.json 2026-10-01 $(ls $W/*/p*.atom)
python3 -I $S/build_data.py $ST/all.json $B/data.json
[ -n "$NEWEST" ] && echo "${NEWEST:0:16}" > $ST/last_seen.txt
rm -rf $W
echo "OK $(date -u +%FT%TZ)"
