# Part C (C_PREREG.md). Research only: reads HistData zips earlier batches downloaded, fetches missing free HistData files into $CACHE.
set -e
Z="$TMPDIR/zips"; mkdir -p "$Z" "$CACHE/hd"
for d in "$EDGEDESK"/*/work/zips "$CACHE/hd"; do
  [ -d "$d" ] || continue
  for f in "$d"/*.zip; do
    [ -e "$f" ] || continue
    [ "$(wc -c < "$f")" -gt 2000 ] && [ ! -e "$Z/$(basename "$f")" ] && ln -s "$f" "$Z/$(basename "$f")" || true
  done
done
for p in NSXUSD SPXUSD XAUUSD; do
  for y in $(seq 2010 2025); do [ -e "$Z/${p}_$y.zip" ] || { bash hd_get.sh $p $y "" "$CACHE/hd" || true; [ -s "$CACHE/hd/${p}_$y.zip" ] && ln -sf "$CACHE/hd/${p}_$y.zip" "$Z/"; sleep 2; }; done
  for m in $(seq 1 12); do f="${p}_2026$(printf %02d $m).zip"; [ -e "$Z/$f" ] || { bash hd_get.sh $p 2026 $m "$CACHE/hd" || true; [ -s "$CACHE/hd/$f" ] && ln -sf "$CACHE/hd/$f" "$Z/"; sleep 2; }; done
done
echo "zips: $(ls "$Z" | wc -l)"; ls "$Z" | tr '\n' ' '; echo
"$PY" -I export_c.py "$Z" "$OUT/c_out.json"
