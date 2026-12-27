#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
dest=19_ficha_real/ficha_oficial.pdf
if [ -e "$dest" ]; then echo "Ya existe $dest; no se sobrescribe."; exit 0; fi
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT
curl -fL --max-time 60 -o "$tmp" 'https://www.brother-usa.com/-/media/brother/product-catalog-media/documents/2023/12/14/21/50/hl-l2405w_brochure.pdf'
if [ "$(head -c 5 "$tmp")" != '%PDF-' ]; then echo 'La descarga no es un PDF.' >&2; exit 1; fi
mv -n "$tmp" "$dest"
echo "Guardado: $dest"
