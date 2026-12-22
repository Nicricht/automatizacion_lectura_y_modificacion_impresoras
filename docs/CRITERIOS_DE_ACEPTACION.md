# Criterios de aceptación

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
