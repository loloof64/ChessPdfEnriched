#!/bin/bash
# Regenerates the cached PDFs of Ebooks/DeFabrice into chessbooks/, same folder hierarchy. Failures go to work/regen_failures.txt.
cd "$(dirname "$0")" || exit 1
SRC=~/Documents/Echecs/Ebooks/DeFabrice; DST=~/Documents/Echecs/chessbooks
# only the PDFs that already have a work cache (the 37 validated books)
mapfile -t PDFS < <(find "$SRC" -name '*.pdf' | sort | while read -r f; do b=$(basename "$f" .pdf); [ -d "work/$b/blocks" ] && echo "$f"; done)
: > work/regen_failures.txt; T0=$SECONDS
for i in "${!PDFS[@]}"; do
  p=${PDFS[$i]}; rel=${p#$SRC/}; out="$DST/${rel%.pdf}.chessbook"
  echo "[$((i+1))/${#PDFS[@]}] $rel ($(( (SECONDS-T0)/60 )) min)" >&2
  mkdir -p "$(dirname "$out")"
  W=(); [ "$(find "$SRC" -name "$(basename "$p")" | wc -l)" -gt 1 ] && W=(--work "work/${rel%.pdf}")  # same file name in several folders: separate cache
  .venv/bin/python make_chessbook_cli.py "$p" -o "$out" "${W[@]}" >/dev/null 2>>work/regen_errors.txt || echo "$rel" >> work/regen_failures.txt
done
echo "Done in $(( (SECONDS-T0)/60 )) min; failures: $(wc -l < work/regen_failures.txt) (work/regen_failures.txt)" >&2
