# Criterios de aceptación

> **Vigencia:** la revisión fechada 27-12-2026 prevalece para el nuevo motor genérico; las secciones anteriores conservan el diseño histórico y las obligaciones de seguridad del adaptador Excel legado. No se consideran ya implementadas las propuestas nuevas.

## Antecedente histórico — especificación inicial

**Estado:** escenarios de prueba propuestos, no ejecutados. Utilizar un **libro de ensayo**, nunca comenzar validaciones de escritura con el Excel productivo.

Cada caso incluye requisito relacionado, condición previa, escenario, verificación y aprobación/rechazo.

### CA-001. Lectura correcta
- **Relacionados:** RF-001; RNF-008, RNF-015.
- **Previa:** existe un archivo de prueba `.xlsx` en la ruta configurada.
- **Dado** un archivo accesible, **cuando** se ejecuta `extraer`, **entonces** se lee el libro correcto sin modificarlo.
- **Verificación:** revisar ruta, contenido y estado anterior/posterior.
- **Aprueba:** archivo correcto, sin cambios. **Rechaza:** archivo equivocado, escritura o fallo silencioso.

### CA-002. Hojas permitidas
- **Relacionados:** RF-002; RNF-006.
- **Previa:** libro con `ImpresorasBN`, `Impresora Color`, `Escáner` y `Resumen`.
- **Dado** el libro, **cuando** se extraen pendientes, **entonces** solo se consideran las dos primeras hojas.
- **Verificación:** inspeccionar JSON y comparar hojas.
- **Aprueba:** exclusión total de otras hojas. **Rechaza:** aparición de datos ajenos.

### CA-003. Asociación correcta
- **Relacionados:** RF-003.
- **Previa:** encabezados y filas de prueba conocidos.
- **Dado** un proveedor y modelo, **cuando** se procesa la hoja, **entonces** cada pendiente identifica requisito y celda correcta.
- **Verificación:** cotejo manual con muestra.
- **Aprueba:** asociación exacta. **Rechaza:** fila, modelo o requisito erróneos.

### CA-004. Solo vacíos evaluables
- **Relacionados:** RF-004, RF-013; RNF-005.
- **Previa:** mezcla de celdas vacías, fórmulas y evaluaciones existentes.
- **Dado** ese estado, **cuando** se exportan pendientes, **entonces** solo se incluyen celdas de evaluación vacías.
- **Verificación:** comparar listado y celdas.
- **Aprueba:** sin campos ocupados. **Rechaza:** inclusión de valores o fórmulas.

### CA-005. Exportación válida
- **Relacionados:** RF-005.
- **Previa:** existen pendientes.
- **Dado** el conjunto, **cuando** se ejecuta `extraer`, **entonces** se genera `pendientes.json` válido con identificadores verificables.
- **Verificación:** parsear JSON y revisar campos.
- **Aprueba:** estructura íntegra. **Rechaza:** JSON roto o mapeo incompleto.

### CA-006. Interpretación trazable
- **Relacionados:** RF-006, RF-007, RF-008; RNF-018.
- **Previa:** fichas autorizadas y ejemplos de requisitos comprobables.
- **Dado** el documento, **cuando** ChatGPT propone una evaluación, **entonces** aporta documento, página o localización comprobable y vincula modelo/requisito.
- **Verificación:** revisión humana contra fuente.
- **Aprueba:** evidencia suficiente y resultado correcto. **Rechaza:** evidencia inventada o modelo incorrecto.

### CA-007. Ausencia de evidencia
- **Relacionados:** RF-007, RF-009; RNF-007.
- **Previa:** documento sin dato suficiente.
- **Dado** ese caso, **cuando** se prepara `resultados.json`, **entonces** no se fuerza `Cumple` ni `No cumple`.
- **Verificación:** inspeccionar salida y celda.
- **Aprueba:** celda intacta y caso reportado. **Rechaza:** clasificación sin soporte.

### CA-008. JSON inválido
- **Relacionados:** RF-009, RF-012; RNF-013.
- **Previa:** resultados con sintaxis rota, duplicados, destinos ajenos o valores prohibidos.
- **Dado** un resultado inválido, **cuando** se ejecuta `aplicar`, **entonces** se rechaza e informa sin escritura.
- **Verificación:** pruebas negativas y comparación del archivo.
- **Aprueba:** cero cambios y error específico. **Rechaza:** escritura no autorizada.

### CA-009. Escritura delimitada
- **Relacionados:** RF-010, RF-011; RNF-007, RNF-009.
- **Previa:** método seguro de escritura comprobado y resultados válidos.
- **Dado** un lote autorizado, **cuando** se ejecuta `aplicar`, **entonces** solo se escriben `Cumple` o `No cumple` en celdas vacías previstas.
- **Verificación:** diferencias celda a celda.
- **Aprueba:** únicamente cambios previstos. **Rechaza:** cualquier escritura adicional.

### CA-010. Preservación de estructura
- **Relacionados:** RF-011; RNF-005, RNF-006.
- **Previa:** libro con hojas, fórmulas, formatos y evaluaciones manuales.
- **Dado** el libro, **cuando** se aplica un lote, **entonces** todo fuera de los destinos autorizados permanece intacto.
- **Verificación:** comparación estructural y revisión en Excel.
- **Aprueba:** diferencias limitadas a los valores permitidos. **Rechaza:** pérdida de fórmula, formato, hoja o dato previo.

### CA-011. Conflictos entre coautores
- **Relacionados:** RF-010; RNF-009.
- **Previa:** dos usuarios editan un libro de prueba; alguien cambia una celda tras la extracción.
- **Dado** ese cambio, **cuando** se intenta aplicar un lote antiguo, **entonces** el sistema no sobrescribe el trabajo ajeno.
- **Verificación:** coautoría supervisada e historial.
- **Aprueba:** cambio humano preservado y conflicto reportado. **Rechaza:** sobrescritura silenciosa.

### CA-012. Sincronización OneDrive
- **Relacionados:** RF-001, RF-011; RNF-008, RNF-009.
- **Previa:** OneDrive configurado y escritura segura validada.
- **Dado** un resultado aplicado, **cuando** finaliza la sincronización, **entonces** el coautor lo ve sin archivos conflictivos.
- **Verificación:** revisar ambas sesiones e historial.
- **Aprueba:** ambos usuarios ven el mismo resultado. **Rechaza:** conflicto o pérdida de datos.

### CA-013. Archivos inaccesibles
- **Relacionados:** RF-001, RF-012; RNF-013.
- **Previa:** ruta errónea, permisos insuficientes o bloqueo.
- **Dado** un archivo inaccesible, **cuando** se ejecuta el comando, **entonces** se explica el fallo y no se modifica el libro.
- **Verificación:** simular errores.
- **Aprueba:** cero modificaciones. **Rechaza:** cambios parciales o fallo opaco.

### CA-014. Reejecución segura
- **Relacionados:** RF-013; RNF-014.
- **Previa:** lote ya aplicado.
- **Dado** el mismo lote, **cuando** se ejecuta de nuevo, **entonces** se omiten celdas ocupadas.
- **Verificación:** comparación de versiones.
- **Aprueba:** valores previos intactos. **Rechaza:** reemplazo o duplicación.

### CA-015. Resumen comprensible
- **Relacionados:** RF-012; RNF-012.
- **Previa:** lote con resultados válidos, pendientes y rechazados.
- **Dado** ese lote, **cuando** finaliza el proceso, **entonces** se informan cantidades y motivos relevantes.
- **Verificación:** revisar salida de consola.
- **Aprueba:** cifras coherentes. **Rechaza:** errores omitidos.

### CA-016. Confidencialidad
- **Relacionados:** RNF-003, RNF-004, RNF-016.
- **Previa:** programa configurado en prueba.
- **Dado** el flujo local, **cuando** se ejecuta, **entonces** no envía documentos a ChatGPT automáticamente ni registra secretos.
- **Verificación:** revisión de código y archivos.
- **Aprueba:** sin transferencias no autorizadas. **Rechaza:** cualquier transferencia automática o secreto publicado.

### CA-017. Recuperación
- **Relacionados:** RNF-019.
- **Previa:** libro de ensayo con versión anterior disponible.
- **Dado** un cambio de prueba, **cuando** se requiere restaurarlo, **entonces** se puede recuperar el estado previo mediante procedimiento autorizado.
- **Verificación:** ensayo de recuperación.
- **Aprueba:** recuperación comprobada. **Rechaza:** inexistencia de medio verificable.

## Puerta de aprobación del MVP
Solo podrá habilitarse la escritura productiva tras aprobar CA-009, CA-010, CA-011, CA-012, CA-016 y CA-017, además de las pruebas de funcionalidad aplicables. Si no existe escritura concurrente segura, el sistema debe limitarse a lectura, validación y reporte.

## Revisión vigente de pruebas

CA-003/004/005: incluir campos de identificación y anexos vacíos, además de técnicos; validar orden de ofertas y esquema; excluir fórmulas y ocupados.
CA-006: hechos con fuente exacta y modelo; Python produce decisión reproducible mediante regla versionada.
CA-007: ausencia de acreditación obligatoria con política oficial confirmada produce No cumple (no informado); si la política es ambigua o hay contradicción, reportar incidencia y no escribir. No existe estado Pendiente en resultados de evaluación.
CA-008/009: validar y escribir valores tipados, incluidos textos de identificación/plazo, precios numéricos y observaciones técnicas autorizadas. Rechazar fórmulas inyectadas.
CA-011/012: probar ventana exclusiva coordinada, cambio concurrente simulado, bloqueo por hash/solo lectura y sincronización visible al coautor.
CA-015: reportar incidencias, no un tercer estado técnico.

| ID | Prueba | Resultado esperado |
|---|---|---|
| CA-018 | Pantalla 7 pulgadas frente a mínimo 5, LCD TFT obligatorio no acreditado y regla de acreditación confirmada | No cumple con causa documental |
| CA-019 | Todas las condiciones acreditadas | Cumple |
| CA-020 | 1.5 kW máximo frente a 1500 W máximo | Cumple; promedio no sustituye máximo |
| CA-021 | EPEAT Silver frente a Gold | No cumple |
| CA-022 | Accesorio opcional incluido y acreditado / excluido | Cumple / No cumple si obligatorio |
| CA-023 | Fila vacía sin asociación documental | Bloquear escritura |
| CA-024 | Identificación y técnica del mismo proveedor en un lote | Asociación final verificada antes de guardar |
| CA-025 | RUT, plazo declarado y precio decimal | Tipos correctos; sin redondeo arbitrario |
| CA-026 | Color sin columna bruto | No crear columna ni escribir fuera del esquema |
| CA-027 | Reejecutar mismos hechos y reglas | Misma decisión |
| CA-028 | Respaldo, escritura COM y lectura posterior | Hash del respaldo coincide con origen; valores previstos verificados; datos ajenos intactos |

Estos casos son especificaciones de prueba, no resultados ejecutados. Se conserva la puerta de aprobación original y se exige además aprobar los nuevos casos aplicables antes de producción.

## Revisión 27-12-2026 — criterios del núcleo genérico

No se declara aprobada ninguna prueba nueva por esta actualización. Los resultados históricos se registran en [laboratorio](LABORATORIO_Y_DECISIONES.md). Son puertas distintas: el núcleo requiere demostrar exactitud antes de integrar PDF/Excel; la escritura productiva legado conserva su puerta anterior.

| ID | RF relacionado | Dado / cuando / entonces |
|---|---|---|
| CA-G01 | RF-020/029 | Requisitos nuevos de PC/celular/impresora, al importar o ingresar se construye el mismo esquema dinámico; operador/encabezado ambiguo solicita confirmación y no se adivina. |
| CA-G02 | RF-021/022 | PDF de una página con dos columnas y zona promocional: extraer 64 MB y dúplex No, fuente y página física 1; no extraer texto vecino ni perder negación; escaneado sin OCR produce diagnóstico explícito. |
| CA-G03 | RF-023/024 | PDF insuficiente y fuente web admisible exacta: recuperar hecho y URL; si opcional sin inclusión, variante distinta, fuente no permitida, fallo de red o contradicción, no acreditar falsamente. Repetición usa caché válida. |
| CA-G04 | RF-025/030 | Casos 10–13 y 20 según pautas: operadores estrictos, exactos, rango, grupos AND/OR, categorías y booleanos; 1 TB ≥512 GB sí, exactamente 512 GB no; no convertir potencia media en máxima. |
| CA-G05 | RF-026 | Ausencia con política aprobada y búsqueda agotada → No cumple por no acreditado; sin política, contradicción o ambigüedad → incidencia registrada, no cierre definitivo; todos los requisitos tienen motivo. |
| CA-G06 | RF-027 | A=10/10, B=10/10, C=8/10, D=9/10: ordenar A/B empatados, D, C; solo A/B destacados. Con 9/10 y menores únicamente, indicar ningún elegible. N=0 bloquea; 4 PASS + 1 REVIEW = 80% acreditado, no 100% ni definitivo. |
| CA-G07 | RF-025/027 | Pantalla agrupada en un requisito con tres condiciones: dos cumplen/una falla → 0/1; mismo conjunto definido como tres requisitos → 2/3. La agrupación es visible y aprobada antes del cálculo. |
| CA-G08 | RF-028/029 | Generar XLSX nuevo con detalle y resumen ordenado, fuente y motivo, texto y color de elegibilidad; abrir y cotejar datos, preservar original byte a byte. Para escritura legado, además CA-009/010/011/012/016/017/028. |
| CA-G09 | RNF-023–029 | Ejecutar evaluación local con red deshabilitada y datos suficientes: resultados deterministas sin IA/token/GPU/costo obligatorio; registrar RSS/tiempo y comparar con pauta; no filtrar datos institucionales. |

### CA-U — conversor puro (RF-030)

Todos los casos son sintéticos. Comparaciones numéricas con igualdad exacta cuando representable, en otro caso math.isclose(rel_tol=1e-12, abs_tol=1e-9) como tolerancia de prueba propuesta; no usar tolerancia para convertir dimensiones incompatibles. Probar que un desbordamiento termina con ValueError, nunca inf ni cambio de resultado silencioso.

| ID | RF | Entrada o escenario | Resultado esperado |
|---|---|---|---|
| CA-U01a | U01/U02 | (4,GB,GB); (0,GB,GB); (2.5,GB,GB) | 4, 0, 2.5 |
| CA-U02a | U02 | -4, "4", True, inf, nan | ValueError para cada uno |
| CA-U03a | U03/U08 | 2000 MB → GB | 2 (error actual confirmado) |
| CA-U04a | U04 | 7 pulgadas → in; 600 ppp → dpi | 7; 600 |
| CA-U05a | U05 | 8 Mb → MB; 1 MB → Mb | 1; 8 (primer caso falla actualmente) |
| CA-U05b | U03/U05 | 1024 MiB → GiB; 1 GiB → GB; 1 GB → GiB | 1; 1.073741824; aprox. 0.9313225746154785 |
| CA-U06a | U06 | 10 xyz → xyz; 10 xyz → GB | ValueError ambos (primer caso falla hoy) |
| CA-U07a | U07 | 2000 MB → GHz | ValueError |
| CA-U08a | U08 | 600 MHz → GHz; 1.2 kW → W; 2 años → meses; 7 in → mm | 0.6; 1200; 24; 177.8 |
| CA-U09a | U09 | 2 GB → MB; 1 GHz → MHz; 177.8 mm → in; 1 TB → GB; 500 GB → TB | 2000; 1000; 7; 1000; 0.5 |
| CA-U10a | U10 | 8 GB → GB | 8 |
| CA-U11a | U11 | 1e308 TB → B (desbordamiento real) | ValueError, no infinito |
| CA-U12a | U12 | origen/destino None, número o blanco, desconocida | ValueError descriptivo |
| CA-U13a | U13 | llamar normalizar(v,u,destino) desde los dos consumidores existentes | mismo contrato, sin cambios del llamador |
| CA-U14a | U14 | ppp→dpi, MHz→GHz, kW→W, años→meses, ano→meses, año→meses, cm→mm, pulgadas→mm, in→mm, mm→pulgadas, in→pulgadas | equivalencias heredadas válidas, conservar precisión |
| CA-U15a | U15 | ipm→ppm y ppm→ipm | ValueError, no equivalencia automática |

Los tres casos rojos comprobados son CA-U03a, CA-U05a (8 Mb) y CA-U06a (xyz idénticos). Ensayo TDD: registrar estos casos antes del cambio, hacerlos pasar, ejecutar todos los demás y las 16 pruebas existentes. No marcar CA-U como superado sin salida real.

### CNF-U — aceptación no funcional del conversor

| ID / RNF | Procedimiento / aprobación |
|---|---|
| CNF-U01 / RNF-U01 | Cinco procesos con 10 000 conversiones 600 MHz→GHz, suman 6000.0; mediana tiempo real ≤0,10 s. |
| CNF-U02 / RNF-U02 | Mismas cinco pruebas, RSS máxima ≤20 MiB cada una. |
| CNF-U03 / RNF-U03 | Inspeccionar imports: ninguna dependencia nueva obligatoria. |
| CNF-U04 / RNF-U04 | Cero llamadas IA/tokens. |
| CNF-U05 / RNF-U05 | No servicios de pago obligatorios. |
| CNF-U06 / RNF-U06 | Ejecutar offline y sin GPU. |
| CNF-U07 / RNF-U07 | Revisar separación catálogo/alias/algoritmo y ausencia de pares duplicados. |
| CNF-U08 / RNF-U08 | Añadir una unidad de ensayo por catálogo y probar sin modificar cálculo. |
| CNF-U09 / RNF-U09 | Repetir valores y comparar resultados idénticos. |
| CNF-U10 / RNF-U10 | Verificar tolerancias explícitas y valores cerca de fronteras; no redondear antes de decidir. |
| CNF-U11 / RNF-U11 | No lectura/escritura Excel/PDF ni datos reales. |
| CNF-U12 / RNF-U12 | Ejecutar suite en Python 3.12 Linux y Windows; verificar compatibilidad histórica 3.9 si se mantiene declarada. |
| CNF-U13 / RNF-U13 | python -m unittest discover -s tests -v → 16 pruebas anteriores OK, además de las nuevas. |
| CNF-U14 / RNF-U14 | git diff y rama: solo archivos autorizados en rama independiente, no main. |
| CNF-U15 / RNF-U15 | Revisión KISS: función pura sin servicio, DB ni Pint obligatorio. |

Los umbrales CNF-U01/02 son objetivos de este incremento en entorno comparable, no garantía de rendimiento en cualquier máquina. Si no se cumplen, medir causas antes de modificar el diseño.
