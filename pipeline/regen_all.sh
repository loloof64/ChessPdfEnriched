#!/bin/bash
# Regenerates all PDFs of Ebooks/DeFabrice into chessbooks/De_Fabrice/, same folder hierarchy. Failures go to work/regen_failures.txt.
cd "$(dirname "$0")" || exit 1
SRC=~/Documents/Echecs/Ebooks/DeFabrice; DST=~/Documents/Echecs/chessbooks/De_Fabrice
mapfile -t PDFS < <(find "$SRC" -name '*.pdf' | sort)
S=${START:-1}; [ "$S" -gt 1 ] || : > work/regen_failures.txt; T0=$SECONDS  # START=n resumes at book n and keeps the failures list
for i in "${!PDFS[@]}"; do
  [ $((i+1)) -lt "$S" ] && continue
  p=${PDFS[$i]}; rel=${p#$SRC/}; out="$DST/${rel%.pdf}.chessbook"
  echo "[$((i+1))/${#PDFS[@]}] $rel ($(( (SECONDS-T0)/60 )) min)" >&2
  mkdir -p "$(dirname "$out")"
  W=(); [ "$(find "$SRC" -name "$(basename "$p")" | wc -l)" -gt 1 ] && W=(--work "work/${rel%.pdf}")  # same file name in several folders: separate cache
  N=$(pdfinfo "$p" | awk "/^Pages/{print \$2}"); T=$((10 + ${N:-10}))  # limit: 10 min + 1 min/page (a book stuck in a loop becomes a failure)
  run() { timeout ${T}m .venv/bin/python make_chessbook_cli.py "$p" -o "$out" "${W[@]}" >/dev/null 2>>work/regen_errors.txt; }
  run || run || echo "$rel" >> work/regen_failures.txt  # a book that stalled (seen on 2 books that run in 2-4 min alone) gets a second try
done
echo "Done in $(( (SECONDS-T0)/60 )) min; failures: $(wc -l < work/regen_failures.txt) (work/regen_failures.txt)" >&2
