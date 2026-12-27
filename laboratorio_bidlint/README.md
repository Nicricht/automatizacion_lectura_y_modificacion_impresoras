# Laboratorio BidLint: 20 escenarios
Todos los proveedores LAB y sus datos son ficticios. No contienen ofertas institucionales. El caso 19 usa una ficha pública de fabricante, descargada por separado.

## Primera ejecución (Linux/EC2)
Desde la raíz del repositorio, con el entorno virtual activo:
```bash
cd laboratorio_bidlint
bash ejecutar.sh
```
No instala paquetes, no usa IA, no modifica Excel de entrada. Guarda reportes en una carpeta nueva `resultados.*`. Si deseas incluir el caso 19, ejecuta primero `bash descargar_ficha_real.sh` (requiere internet y curl). No se ejecuta ninguna descarga automáticamente.

## Qué prueba cada escenario
| Caso | Prueba | Archivos | Resultado esperado / riesgo |
|---|---|---|---|
| 01 | Control | Proveedor_01.pdf | 5/5 |
| 02 | Sinónimos | Proveedor_02.pdf | 5/5 con interpretación correcta |
| 03 | Español | Proveedor_03.pdf | 5/5 si se reconoce español |
| 04 | Unidades | Proveedor_04.pdf | 5/5 tras normalizar |
| 05 | Ausencia | Proveedor_05.pdf | Garantía no acreditada |
| 06 | Opcional y RAM ampliable | Proveedor_06.pdf | RAM y Wi-Fi no cumplen |
| 07 | Tabla multimodelo | Proveedor_07.pdf | RAM y Wi-Fi no cumplen en modelo ofertado |
| 08 | Contradicción | Proveedor_08.pdf | RAM requiere revisión |
| 09 | Límites inclusivos | Proveedor_09.pdf | 5/5 |
| 10 | Operadores estrictos, igualdad y rango | 10_operadores/ | A: 1/4, B: 4/4 |
| 11 | AND | 11_and/ | A: 1/1, B: 0/1 |
| 12 | OR | 12_or/ | A: 1/1, B: 0/1 |
| 13 | Valores categóricos y booleanos | 13_categorias/ | 2/3 |
| 14 | Separadores chilenos | Proveedor_14.pdf | 5/5 solo si se interpreta 1.500 como 1500 W |
| 15 | PDF escaneado, sin capa de texto | Proveedor_15.pdf | Sin OCR: no acreditar; tras OCR correcto: 5/5 |
| 16 | Evidencia distribuida | 16_paquete/ | 5/5 si une documentos del mismo modelo |
| 17 | Modelos de nombre similar | 17_modelos/ | 3/5; LAB-700X no está ofertado |
| 18 | Excel horizontal | 18_excel_horizontal/ | 5/5 tras mapear columnas; error de lectura es diagnóstico |
| 19 | Ficha real | 19_ficha_real/ | 1/2; descargar PDF oficial |
| 20 | Otras categorías | 20_otras_categorias/ | PC 3/3, celular 2/3 |

`pauta.csv` y `pauta_especial.csv` contienen resultados de referencia humanos, NO salidas ejecutadas de BidLint. Rango de 5 a 10 se considera inclusivo en este laboratorio. AND/OR se contabilizan aquí cada uno como un requerimiento compuesto; la política definitiva del proyecto sigue por aprobar.

## Cómo interpretar
- PASS solo es aceptable si la evidencia corresponde al modelo ofertado y demuestra la condición.
- DEVIATION: incumplimiento demostrado; MISSING: no acreditado; REVIEW: revisar evidencia.
- No transformar MISSING ni REVIEW en PASS. Si la política aplicable cierra la falta de acreditación como No cumple, guardar el motivo; una contradicción no resuelta impide una conclusión definitiva automática.
- Un error de formato, un operador no reconocido o una comparación incorrecta señala una limitación de BidLint, no un incumplimiento técnico de la oferta.
- Los porcentajes de referencia son conteo simple; no implican adjudicación.
- El laboratorio no implementa OCR, investigación web ni importador horizontal. Los casos detectan si estas capacidades faltan.
- La ficha oficial (caso 19) no se incluye en Git por tratarse de documentación externa. La URL y los hechos verificados se encuentran en su carpeta.
