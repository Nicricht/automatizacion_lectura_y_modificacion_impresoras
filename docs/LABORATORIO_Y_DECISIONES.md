# Laboratorio Bidlint y decisiones técnicas — 27-12-2026

**Alcance:** registro de pruebas realmente reportadas por el operador en Linux/EC2, inspección de código y alternativas. No es una certificación ni una nueva ejecución. Los archivos de prueba son sintéticos salvo la ficha pública del caso 19. Referencias: [laboratorio](../laboratorio_bidlint/README.md), [pauta base](../laboratorio_bidlint/pauta.csv), [pauta especial](../laboratorio_bidlint/pauta_especial.csv), [estado](estado-evaluador.md). Los resultados bajo resultados.* quedaron en el entorno del operador; se transcriben agregados, no datos institucionales.

## 1. Problema y resultado observado

Necesitamos interpretar documentos reales heterogéneos y comparar hechos con requisitos dinámicos, sin IA. Bidlint 1.2.1 ofrece compare, rank, extract, JSON y reportes (rank --output .xlsx genera Ranking, Matrix, Audit); el éxito de proceso no prueba exactitud. Primer control de cuatro requisitos (RAM, pantalla, potencia, garantía) dio A 4 PASS, B y C 3 PASS/1 DEVIATION. Tras ampliar a 20 escenarios se observó:

En las tablas P/D/M/R = PASS/DEVIATION/MISSING/REVIEW. % = score informado por Bidlint, **no** porcentaje de cumplimiento de nuestro sistema.

| Oferta base | Pauta humana resumida | Sin alias %; P/D/M/R | Con alias %; P/D/M/R |
|---|---|---|---|
| 01 | 5/5 | 100; 4/0/0/1 | iguales |
| 02 | 5/5 | 75; 3/0/1/1 | 100; 4/0/0/1 |
| 03 | 5/5 español | 0; 0/0/4/1 | 100; 3/0/0/2 |
| 04 | 5/5 tras conversión | 100; 2/0/0/3 | iguales |
| 05 | garantía no acreditada | 75; 3/0/1/1 | iguales |
| 06 | 3/5; RAM y Wi-Fi fallan | 60; 3/0/2/0 | 60; 3/1/1/0 |
| 07 | 3/5 modelo ofertado | 0; 0/0/5/0 | iguales |
| 08 | contradicción RAM; otros 4 acreditados | 100; 4/0/0/1 | iguales |
| 09 | 5/5 límites inclusivos | 100; 4/0/0/1 | iguales |
| 14 | 5/5 separadores chilenos | 100; 3/0/0/2 | iguales |
| 15 | escaneado, 5/5 solo tras OCR adecuado | 0; 0/0/5/0 | iguales |

| Caso | Pauta | Resultado real | Hallazgo / pendiente |
|---|---|---|---|
| 10 operadores | A 1/4; B 4/4 | ambos 0%; 0/0/0/4 | estrictos, igualdad y rango requieren soporte verificable |
| 11 AND | A 1/1, B 0/1 | ambos 100%; 1/0/0/0 | falso PASS de B; investigar análisis de composición |
| 12 OR | A 1/1, B 0/1 | ambos 0%; 0/0/1/0 | OR no resuelto |
| 13 categorías | 2/3 | 0%; 0/0/0/3 | cualitativos/booleanos no comparados |
| 16 paquete | 5/5 | 100%; 4/0/0/1 | une evidencia, Wi-Fi queda REVIEW |
| 17 modelos | 3/5 modelo ofertado | 0%; 0/0/0/5 | mezcla dos modelos como conflicto, no separa oferta |
| 18 Excel horizontal | 5/5 tras mapear | internal_error: requiere encabezado explícito requirement/specification dentro de primeras 20 filas pobladas | adaptador/importación necesarios; un error de lectura no es incumplimiento |
| 19 ficha pública | 1/2 | 50%; 1/0/1/0 | pérdida de dúplex No, confirmado abajo |
| 20 PC | 3/3 | 100%; 1/0/0/2 | RAM PASS, TB/GB REVIEW, SSD REVIEW |
| 20 celular | 2/3 | 66,7%; 2/1/0/0 | RAM 8 GB, 256 GB, batería 3500 frente a 4000 mAh: correcto |

No se hizo auditoría completa por requisito de todas las salidas del ranking. En los casos 08 y 06 no inferir correspondencia de todos los estados con la pauta a partir de agregados. Los ejemplos con REVIEW excluidos del score pueden mostrar 100% sin 100% de PASS; no usar score directamente para elegibilidad. Alias mejora coincidencia pero no demuestra unidad, exactitud de modelo ni suficiencia.

## 2. Causa confirmada del caso 19

Documento Brother HL-L2405W: descarga original 404; copia pública espejo obtenida por curl, 523 kB, una página física. Ver [fuente y limitaciones](INVESTIGACION_EVIDENCIA.md). Ficha dice Automatic Duplex Capability No y Memory (std.) 64 MB. Bidlint extract conserva memoria, omite dúplex. Instalación experimental de fonttools eliminó advertencias de codificación CFF, no solucionó MISSING.

Ruta de código inspeccionada en la instalación de Bidlint 1.2.1 (repositorio de referencia: https://github.com/yigitcan-ozturk/bidlint):
- pdf.py extract_pages(path, layout=True) usa pypdf extract_text en modo layout, conserva espacios y números de página (desde 1); extract_positioned_pages aporta geometría.
- parse.py parse_vendor_facts (línea 576 en versión observada), _split_lines, _split_layout_columns, _table_headers, _table_row_fact, _geometry_merged_rows, _coordinate_sparse_rows reconstruyen tablas con encabezados explícitos.
- _KEY_VALUE requiere dos puntos, _TWO_COLUMN tab o dos espacios, _NUMERIC_VALUE valor numérico completo + unidad opcional. _parse_structured_vendor_line obtiene par etiqueta/valor; _make_vendor_fact guarda parameter, raw_value, value, unit, SourceRef. _parse_numeric_value devuelve None para No; eso no significa que sea falso ni que carezca de valor documental.
- Fila en layout: ["Automatic Duplex Capability", "No", "At Brother, our green initiative is simple. We strive to take responsibility,"]. La tercera columna pertenece a texto promocional contiguo.
- _paired_layout_facts acepta exactamente cuatro columnas y dos valores numéricos; para esta fila retorna None. En parse_vendor_facts líneas 711–713, el filtro conservador len(columns) >= 3 incrementa index y continúa; omite la fila antes de _parse_structured_vendor_line.
- Se confirmó dinámicamente en pdb (breakpoint condicionado, inspección columns/len/paired, ejecución next hasta continue). La biblioteca PDF sí tenía el texto. No es una ausencia del documento, ni un fallo que se resuelva exclusivamente con alias. No eliminar el filtro indiscriminadamente: introduciría asociaciones falsas en tablas multimodelo.
- Incluso recuperando No, la comparación cualitativa/booleana requiere motor tipado; las pruebas 13 lo muestran. No se comprobó aún una corrección integral de Bidlint.

## 3. Extracción y consumo de recursos

Mediciones únicas en EC2, /usr/bin/time -v, incluyen arranque y salida de consola; RSS máxima en KiB, no coste puro del algoritmo. PDF de una página. No extrapolar a todos los documentos.

| Alternativa | Tiempo real | RSS | Observación |
|---|---:|---:|---|
| Bidlint compare | 0,79 s | 44916 | 64 MB PASS, dúplex MISSING |
| pypdf texto normal | 0,46 s | 38832 | recupera línea dúplex No; también texto corrido |
| pdfplumber texto | 0,72 s | 52772 | mezcla texto de columnas en fila |
| pdfplumber recorte 65% | 0,91 s | 55140 | conserva dúplex, incluye texto parcial ajeno; no regla universal |
| pdfplumber extract_tables | 0,76 s | 54596 | cinco encabezados, no valores de las filas |
| PyMuPDF get_text | 0,27 s | 56380 | separa etiqueta y No; mayor RSS observado |

PyMuPDF get_text('blocks') devolvió bloques 33–36, cada uno con par etiqueta/valor: dúplex No, Display 1-line LCD, Processor 600 MHz, Memory (std.) 64 MB. Bloques incluyen coordenadas, texto, número de bloque y tipo. Filtrar exactamente etiquetas requeridas permitió recuperar los dos hechos; **no** basta tomar todos los bloques de dos líneas (también TN830 y encabezados). No transformar en dict sin detectar duplicados: sobrescribiría evidencia contradictoria. La extracción de una ficha no prueba generalización; medir PDF con múltiples páginas/modelos, texto corrido, tablas y escaneados. OCR no probado.

Experimentos de interpretación: mapa exacto yes/no/sí/si → booleanos; No = False, no se debe confundir con None. Regex fullmatch numérico reconoce 64 MB, 64MB, 600 MHz, 1.5GB; no reconoce No, Up to 30ppm, 1200 x 1200 dpi ni 1,5 GB. Prefijo opcional up to permite capturar límite, pero conservar significado. 35,000 tiene significado distinto según configuración regional (35000 inglés, 35 español). No eliminar separadores indiscriminadamente. Mantener texto original y resolver idioma/formato conocido o incidencia. Los alias semánticos se validan; no convertir por similitud textual sola.

## 4. Motor propio y conversor: pruebas y causas

Se inspeccionaron módulos listados en [arquitectura](ARQUITECTURA.md). REGLAS["ImpresorasBN"]["H"] exige táctil, color, LCD TFT, WVGA y mínimo 5 pulgadas. Experimento de hechos sintéticos: A con todas las condiciones → Cumple; B con lcd_tft=False → No cumple. RAM sin dato → Incidencia sin regla oficial aprobada; RAM con duda → Incidencia por contradicción. comparar acepta min/max/igual/referencia, bool estricto; 2 >= 1 sí, 0.5 >= 1 no, 1500 <= 1500 sí, False == True no. 1.2 kW → 1200 W y 2 años → 24 meses. numero rechaza negativo, texto, bool, infinito y NaN (4 de 4 pruebas negativas adicionales reportadas para texto/bool/inf/nan).

16 pruebas existentes (test_investigacion_evidencia y test_reporte_integral) pasaron en 0,003–0,004 s; tiempo total de proceso 0,11 s, RSS 23420 KiB. Cubren conversión existente, cumplimiento, contradicción, modelo incorrecto, ausencia, opcionales, manual web sintético, AND, dominio, RSS, reporte y IDs. **No son pruebas E2E de PDF o OneDrive ni búsqueda viva real.**

| Defecto del conversor actual | Evidencia del operador | Resultado esperado |
|---|---|---|
| D1: .lower() confunde bit y byte | normalizar(8,'Mb','MB') → 8 | 1 |
| D2: catálogo por pares incompleto | normalizar(2000,'MB','GB') → ValueError | 2 |
| D3: identidad antes de validación | normalizar(10,'xyz','xyz') → 10 | ValueError |

Suite de tres casos rojos: FAIL, ERROR, FAIL (2 fallos + 1 error), no se corrigió aún. La función normalizar se llama desde evaluar_tecnico y clasificar; no cambiar contrato ni normalización textual canon en evaluador_impresoras.py (uso distinto). número finito no negativo se puede reutilizar. Pruebas de factores base en Python confirmaron 2 GB↔2000 MB, 1 TB→1000 GB, 500 GB→0.5 TB, 1024 MiB→1 GiB, 1 GiB→1.073741824 GB, 1 GB→0.9313225746154785 GiB, 8 Mb→1 MB; familias diferentes se rechazaron en prototipo puntual.

| Comparación | Tiempo real | RSS KiB |
|---|---:|---:|
| normalizar propio 1 conversión 600 MHz → GHz | 0,02 s | 10548 |
| Pint 0.26.2, misma conversión | 0,53 s | 40104 |
| Pint 2000 MB → GB | 0,57 s | 39776 |
| propio 10 000 conversiones MHz → GHz | 0,04 s | 10548 |
| Pint 10 000 conversiones (un UnitRegistry) | 1,05 s | 39948 |

Ambos devuelven 6000.0 en el lote. Pint es funcional, pero el peso/tiempo medido no justifica dependencia obligatoria para nuestro catálogo acotado. Estas mediciones incluyen importación; no prometen factor de rapidez universal. La función nueva debe medirse por separado, no usar las cifras de la antigua como prueba de aceptación.

## 5. Decisiones trazables

| ID / problema | Evidencia | Alternativas | Decisión y justificación | Estado | Validación |
|---|---|---|---|---|---|
| DT01 extracción de documentos | caso 19 y 07/15/17 | Bidlint sin cambios, pypdf normal/layout, pdfplumber, PyMuPDF, OCR | conservar Bidlint como comparador de laboratorio; priorizar candidatos locales por etiqueta/estructura; PyMuPDF prometedor, no obligatorio aún | Confirmada en enfoque, biblioteca pendiente | corpus y precisión por hecho/modelo, licencia y recursos |
| DT02 filtro de 3 columnas | pdb, línea 711 | quitar filtro, separar zonas, extraer por etiqueta/coordenadas | no parchear Bidlint; ensayar adaptador externo conservador | Propuesta | negativos multimodelo y columnas promocionales |
| DT03 unidades | D1–D3, mediciones Pint | pares manuales, Pint, catálogo familia/factor | catálogo propio estándar con alias explícitos, caso preservado y validación | Elegida para siguiente incremento (sin implementar) | CA-U01–U15 y CNF-U |
| DT04 cualitativos/AND/OR | casos 10–13 | delegar a Bidlint, reutilizar reglas propias o crear motor pesado | reutilizar comparación tipada y AND actuales; extender gradualmente a operadores, OR y categorías | Confirmada dirección, implementación pendiente | pauta por condición y grupos |
| DT05 evidencia e identidad | caso 17 y clasificación propia | usar primera coincidencia, mezclar modelos, validación de identidad/configuración | validar identidad/admisibilidad antes de acreditar; revisión contradicción | Confirmada | casos de SKU/variantes/opcionales, falsos positivos cero |
| DT06 score y ranking | 100% con REVIEW | usar score externo o recalcular | porcentaje de C/N y elegibilidad por totalidad, empatados sin desempate | Confirmada | CA-G06–G07 |
| DT07 importación/salida Excel | caso 18 y Excel legado fijo | exigir plantilla rígida, mapeo configurable y exportación nueva | Excel entrada/salida, mapeo y validación; no romper original | Confirmada | CA-G01/G08, puertas legado |
| DT08 IA/coste | motor propio determinista y casos sintéticos | LLM, embeddings/RAG, reglas/regex/alias/caché | sin IA ni tokens, sin GPU; buscar fragmentos localmente, red solo investigación pública permitida | Confirmada | offline y revisión dependencias |
| DT09 almacenamiento | JSON de scripts y ausencia de historial requerido | Excel como DB, SQLite, PostgreSQL, memoria y JSON | memoria + JSON temporal, exportar Excel; DB se posterga | Propuesta recomendada | sesiones con múltiples ofertas y auditoría |
| DT10 escritura colaborativa | error COM posterior, sin solución verificada | guardar directo, copia o COM con salvaguardas | generar nuevo archivo por defecto; preservar bloqueo legado | Confirmada | CA originales de seguridad |

## 6. Catálogo candidato para DT03

Factor por familia: origen y destino deben ser conocidos y compatibles; usar factor a unidad base y calcular cociente. Datos en bits (b=1, B=8; Mb=10^6, MB=8×10^6, Gb=10^9, GB=8×10^9, TB=8×10^12, MiB=8×2^20, GiB=8×2^30, TiB=8×2^40). Extender prefijos solo mediante catálogo explícito. Frecuencia Hz=1, kHz=10³, MHz=10⁶, GHz=10⁹; longitud mm=1, cm=10, m=1000, in=25.4; potencia W=1, kW=1000; garantía meses=1, año=12 (convención contractual, no duración física universal). dpi/ppp (contexto impresión), hojas, ppm e ipm son categorías de unidades específicas: ppm e ipm se mantienen incompatibles. Alias aprobados de legado: pulgadas/pulgada→in, años/ano/año→año, ppp→dpi en contexto de resolución; admitir variantes de idioma adicionales solo con pruebas. No aplicar lower indiscriminadamente a símbolos; revisar equivalencias heredadas sensibles a mayúsculas sin confundir Mb y MB. Unidad desconocida igual a sí misma no es válida.

## 7. Alternativas y pruebas pendientes

Bibliotecas efectivamente probadas: Bidlint, pypdf, fonttools, pdfplumber, PyMuPDF, Pint, openpyxl (generación/lectura), unittest y regex de Python. Repositorio externo identificado: Bidlint; no hay resultados reproducibles disponibles aquí de otros repositorios de evaluación; no afirmar haberlos validado. OCR (p. ej. Tesseract), extractores de tablas alternativos, matching semántico sin IA, licencia de PyMuPDF y pruebas de fuentes web reales permanecen por evaluar si el corpus lo exige. No instalar más dependencias sin justificar.

Pendientes: reproducir suite roja de conversión como tests nombrados; implementar conversor puro, repetir 16 tests y nuevos CA, benchmark cinco ejecuciones; construir adaptador de candidatos y probar página/modelo/duplicados; comparar contra pauta completa, incluir OCR solo si justificado; operadores y grupos; importación, agregación y exportación; validar política oficial y límites de búsqueda; producción COM sigue bloqueada. Plan en [estado](estado-evaluador.md).
