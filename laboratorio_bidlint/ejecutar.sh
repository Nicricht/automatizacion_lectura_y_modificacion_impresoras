#!/usr/bin/env bash
# Ejecutar con el entorno virtual activo. No modifica archivos de entrada.
set -u
cd "$(dirname "$0")"
if ! command -v bidlint >/dev/null 2>&1; then echo 'Activa el entorno virtual que contiene bidlint.' >&2; exit 1; fi
out=$(mktemp -d resultados.XXXXXXXX)
echo "Resultados: $out"
bidlint --version | tee "$out/version.txt"
run() {
  local name=$1; shift
  echo "=== $name ==="
  bidlint "$@" >"$out/$name.log" 2>&1
  local status=$?
  cat "$out/$name.log"
  printf '%s,%s\n' "$name" "$status" >> "$out/ejecuciones.csv"
}
printf 'caso,codigo_salida\n' > "$out/ejecuciones.csv"
run base rank requerimientos.xlsx Proveedor_0*.pdf Proveedor_14.pdf Proveedor_15.pdf --output "$out/base.xlsx"
run aliases rank requerimientos.xlsx Proveedor_0*.pdf Proveedor_14.pdf Proveedor_15.pdf --aliases aliases.json --output "$out/aliases.xlsx"
for folder in 10_operadores 11_and 12_or; do
  run "$folder" rank "$folder/requerimientos.xlsx" "$folder"/Proveedor_*.pdf --output "$out/$folder.xlsx"
done
run 13_categorias compare 13_categorias/requerimientos.xlsx 13_categorias/Proveedor_13.pdf --output "$out/13.json"
run 16_paquete compare requerimientos.xlsx 16_paquete/Proveedor_16 --output "$out/16.json"
run 17_modelos compare requerimientos.xlsx 17_modelos/Proveedor_17 --output "$out/17.json"
run 18_importacion compare 18_excel_horizontal/requerimientos.xlsx 18_excel_horizontal/Proveedor_18.pdf --output "$out/18.json"
if [ -s 19_ficha_real/ficha_oficial.pdf ]; then
  run 19_ficha_real compare 19_ficha_real/requerimientos.xlsx 19_ficha_real/ficha_oficial.pdf --output "$out/19.json"
else
  echo 'Caso 19 omitido: ejecutar bash descargar_ficha_real.sh para disponer del PDF.'
  printf '19_ficha_real,OMITIDO\n' >> "$out/ejecuciones.csv"
fi
for category in computadores celulares; do
  folder="20_otras_categorias/$category"
  run "20_$category" compare "$folder/requerimientos.xlsx" "$folder"/Proveedor_*.pdf --output "$out/20_$category.json"
done
echo "Revisa $out/ejecuciones.csv, los informes y las pautas. Codigo de salida 0 no implica que los resultados coincidan con la pauta."
