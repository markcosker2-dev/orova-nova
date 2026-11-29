#!/bin/bash
# build_batch.sh plan.tsv  -> renders every row: <video file or URL> TAB <variant> TAB <hook or -> [TAB <title>]
# Use "-" for an empty hook; empty tab fields collapse. Exits 1 if any row failed or hit STOP.
[ -r "${1:-}" ] || { echo "usage: build_batch.sh plan.tsv (file not readable: ${1:-none})"; exit 1; }
HERE="$(cd "$(dirname "$0")" && pwd)"; FAILED=0
while IFS=$'\t' read -r src n hook title || [ -n "$src" ]; do
  [ -z "$src" ] && continue
  "$HERE/make_variant.sh" "$src" "$n" "${hook:--}" ${title:+"$title"} < /dev/null || { echo "FAILED ($?): $src v$n"; FAILED=1; }
done < "$1"
exit $FAILED
