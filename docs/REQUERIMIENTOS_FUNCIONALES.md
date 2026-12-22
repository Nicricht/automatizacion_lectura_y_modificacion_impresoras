# Requerimientos funcionales

> **Vigencia:** la sección «Revisión vigente» al final de este documento prevalece sobre las disposiciones anteriores incompatibles. El texto inicial se conserva como antecedente de trazabilidad.

**Proyecto:** Automatización de lectura y evaluación de impresoras.  
**Estado:** especificación propuesta, sin implementación verificada. El repositorio estaba vacío al inspeccionarlo.  
**Alcance confirmado:** únicamente las hojas `ImpresorasBN` e `Impresora Color`. Las celdas evaluadas contendrán exactamente `Cumple` o `No cumple`. No intervenir `Escáner` ni `Resumen`.

## Convenciones
Prioridad **Alta**: indispensable para el MVP; **Media**: mejora posterior. Python ejecuta tareas mecánicas; ChatGPT interpreta documentos en una interacción manual, **no es una API del programa**. El usuario y Matías revisan y aprueban. Los métodos de escritura concurrente y las reglas institucionales requieren validación.

### RF-001. Acceder al libro Excel original
- **Descripción:** seleccionar y verificar la ruta local del libro compartido y sincronizado por OneDrive.
- **Actor:** usuario configura; Python verifica.
- **Entradas:** ruta de archivo `.xlsx`.
- **Proceso:** comprobar existencia, formato y acceso; evitar libros equivocados.
- **Salidas:** libro identificado o mensaje de error.
- **Prioridad:** Alta. **Dependencias:** ruta y permisos confirmados.

### RF-002. Delimitar las hojas autorizadas
- **Descripción:** operar solo con `ImpresorasBN` e `Impresora Color`.
- **Actor:** Python.
- **Entradas:** libro validado.
- **Proceso:** verificar los nombres de las hojas y excluir las restantes.
- **Salidas:** referencias a hojas admitidas o error.
- **Prioridad:** Alta. **Dependencias:** RF-001.

### RF-003. Identificar proveedor, equipo y requisito
- **Descripción:** identificar fila, proveedor, marca, modelo, encabezado, requisito y celda de evaluación según el diseño **real** del archivo.
- **Actor:** Python; usuario confirma el mapeo.
- **Entradas:** encabezados y filas del Excel.
- **Proceso:** interpretar la estructura validada, sin suponer coordenadas de celdas aún no verificadas.
- **Salidas:** registros de requisitos asociados al equipo correcto.
- **Prioridad:** Alta. **Dependencias:** RF-002 y estructura real confirmada.

### RF-004. Detectar pendientes
- **Descripción:** identificar solo celdas evaluables vacías y conservar valores manuales y fórmulas.
- **Actor:** Python.
- **Entradas:** celdas actuales y mapeo.
- **Proceso:** filtrar vacías dentro del alcance, excluyendo campos no técnicos y ocupados.
- **Salidas:** lista de pendientes.
- **Prioridad:** Alta. **Dependencias:** RF-003.

### RF-005. Exportar pendientes a JSON
- **Descripción:** generar `pendientes.json` para su entrega manual a ChatGPT.
- **Actor:** Python.
- **Entradas:** pendientes, hoja, celda, modelo, requisito y referencia del estado de origen.
- **Proceso:** serializar datos estructurados y comprobar su validez.
- **Salidas:** `pendientes.json`.
- **Prioridad:** Alta. **Dependencias:** RF-004.

### RF-006. Interpretar la documentación técnica
- **Descripción:** analizar fichas y anexos de las ofertas e identificar evidencia asociada al modelo y requisito. Es una **actividad asistida en ChatGPT**, no ejecución automática de Python.
- **Actor:** ChatGPT, a partir de archivos que el usuario decida compartir; revisor humano.
- **Entradas:** `pendientes.json` y documentación **autorizada**.
- **Proceso:** examinar características, fuentes, páginas y posibles contradicciones.
- **Salidas:** evidencia identificada o requisito pendiente.
- **Prioridad:** Alta para el proceso completo. **Dependencias:** RF-005, autorización institucional y documentos disponibles.

### RF-007. Clasificar cumplimiento con evidencia
- **Descripción:** proponer `Cumple` o `No cumple` según requisitos y condiciones oficialmente verificadas; no inferir automáticamente incumplimiento por ausencia de documentación.
- **Actor:** ChatGPT propone; usuario/Matías validan.
- **Entradas:** requisito, datos de la oferta, evidencia y reglas de evaluación verificadas.
- **Proceso:** comparar exigencia y especificación, identificar ambigüedades.
- **Salidas:** resultado justificado o pendiente de revisión.
- **Prioridad:** Alta. **Dependencias:** RF-006 y reglas de bases validadas.

### RF-008. Entregar resultados estructurados
- **Descripción:** crear `resultados.json`, apto para ser importado por Python.
- **Actor:** ChatGPT produce; usuario descarga y guarda.
- **Entradas:** resultados y evidencia.
- **Proceso:** asociar a cada resultado su hoja, celda, modelo, requisito, documento y localización de evidencia.
- **Salidas:** `resultados.json`.
- **Prioridad:** Alta. **Dependencias:** RF-007.

### RF-009. Importar y validar resultados
- **Descripción:** admitir solo resultados completos y correspondientes a pendientes válidos.
- **Actor:** Python.
- **Entradas:** `pendientes.json`, `resultados.json`, libro actual.
- **Proceso:** validar sintaxis JSON, valores permitidos, duplicados, identidad del equipo, destino y evidencia.
- **Salidas:** registros aprobados, omitidos y rechazados con causa.
- **Prioridad:** Alta. **Dependencias:** RF-005 y RF-008.

### RF-010. Detectar cambios y bloquear escrituras inseguras
- **Descripción:** comprobar que la celda siga vacía y el libro conserve el contexto esperado. No prometer seguridad de coautoría solo por utilizar `openpyxl`.
- **Actor:** Python.
- **Entradas:** resultados validados y estado actual del libro.
- **Proceso:** contrastar datos, detectar conflictos conocidos; detener la operación si el método de edición compartida no está validado.
- **Salidas:** autorización de aplicación o informe de bloqueo.
- **Prioridad:** Alta. **Dependencias:** RF-009 y estrategia de escritura probada.

### RF-011. Aplicar resultados al libro original
- **Descripción:** escribir solo `Cumple` o `No cumple` en destinos autorizados de las dos hojas sin sobrescribir evaluaciones existentes.
- **Actor:** Python, tras instrucción del usuario.
- **Entradas:** resultados validados y archivo original.
- **Proceso:** utilizar **únicamente** un mecanismo de escritura comprobado compatible con el entorno colaborativo; cancelar si es inseguro.
- **Salidas:** modificaciones permitidas en el libro original o ninguna modificación.
- **Prioridad:** Alta. **Dependencias:** RF-010; método de escritura aún pendiente de confirmar.

### RF-012. Informar el resultado de ejecución
- **Descripción:** comunicar pendientes, aplicados, omitidos, rechazados y causas de error.
- **Actor:** Python.
- **Entradas:** estado de extracción o aplicación.
- **Proceso:** resumir resultados sin exponer información institucional innecesaria.
- **Salidas:** mensajes en consola.
- **Prioridad:** Alta. **Dependencias:** RF-005, RF-009 y RF-011.

### RF-013. Permitir reejecución sin sobreescritura
- **Descripción:** repetir el flujo sin sustituir decisiones registradas anteriormente.
- **Actor:** Python.
- **Entradas:** Excel actualizado y archivos JSON.
- **Proceso:** comprobar nuevamente las celdas antes de cada aplicación.
- **Salidas:** operaciones omitidas o pendientes actuales, sin duplicaciones.
- **Prioridad:** Alta. **Dependencias:** RF-004, RF-009 y RF-011.

## Responsabilidades del usuario y del sistema

| Fase | Usuario | Python (sistema) | ChatGPT (asistencia externa) |
|---|---|---|---|
| Preparación | Confirmar libro, reglas y autorización documental | Comprobar ruta y estructura | Ninguna |
| Extracción | Ejecutar `python evaluador_impresoras.py extraer` | Leer Excel; exportar `pendientes.json` | Ninguna |
| Evaluación | Compartir únicamente documentos autorizados | No envía documentos a ChatGPT | Interpretar, comparar y justificar |
| Intercambio | Descargar `resultados.json` | Leer archivo local | Generar JSON |
| Aplicación | Revisar e iniciar `python evaluador_impresoras.py aplicar` | Validar, bloquear conflictos y escribir si es seguro | No edita Excel |
| Aprobación | Revisar con Matías y resolver dudas | Mostrar resultados | Aclarar evidencia |

**Importante:** estos comandos son una interfaz **propuesta, no implementada**. El usuario conserva la decisión de compartir información institucional y la aprobación final de evaluaciones.

## Pendiente de validar
1. Estructura exacta de columnas y celdas evaluables en ambos libros/hojas.
2. Bases técnicas y tratamiento de documentos insuficientes.
3. Autorización institucional de procesamiento en ChatGPT.
4. Mecanismo seguro de escritura compartida en OneDrive.
5. Método para conservar la evidencia sin modificar hojas ni columnas ajenas.

## Revisión vigente: registro integral y motor determinista

Esta revisión sustituye las restricciones anteriores de alcance exclusivamente técnico y de clasificación por ChatGPT. Los identificadores originales se conservan.

- RF-003: asociar oferta, número, proveedor, RUT, marca y modelo con evidencia del orden; nunca asignar filas arbitrariamente.
- RF-004/005: inventariar vacíos de identificación, técnicos y anexos; exportar esquema, identidad, estado original y huella del libro.
- RF-006: extraer hechos documentales normalizados por oferta, con archivo, página/localización y fragmento; extracción manual asistida opcional, sin API de IA.
- RF-007: Python decide mediante condiciones obligatorias AND, comparaciones mínimas/máximas, rangos, unidades normalizadas y equivalencias acreditadas permitidas. Un incumplimiento demostrado produce No cumple. Ausencia de acreditación produce No cumple (no informado) únicamente cuando la regla oficial aplicable exige acreditación. No generalizar excepciones observadas en evaluaciones manuales. Contradicciones o reglas no confirmadas bloquean la escritura del caso y generan incidencia, no un tercer estado de evaluación.
- RF-008/009: generar e importar resultados tipados con valor, evidencia, regla, justificación y destino; validar duplicados, identidad, esquema, tipos y ausencia de fórmulas inyectadas.
- RF-010/011: escribir exclusivamente destinos vacíos autorizados mediante Excel COM en ventana coordinada sin coautores, respaldo verificado y revalidación de huella e identidad; verificar después de guardar. No habilitar producción hasta superar criterios de seguridad.
- RF-012/013: reportar aplicados, omitidos, incidencias y conflictos; reejecución sin sobrescritura.
- RF-014: completar empresa, RUT (texto), marca y modelo acreditados; permitir identificación y evaluación en un mismo lote con identidad final validada.
- RF-015: extraer plazo de entrega del anexo 4 conservando unidad, rango y condición declarada; aplicar rechazo solo conforme a bases.
- RF-016: evaluar ficha descriptiva del anexo 5 según reglas oficiales.
- RF-017: extraer precios netos y brutos del anexo 6 como números, sin inventar, redondear arbitrariamente ni confundir totales y precios unitarios.
- RF-018: permitir observaciones técnicas documentadas entre paréntesis tras Cumple o No cumple; conservar valor original de evidencia y motivo separado.
- RF-019: registrar localmente cada decisión y modificación, respaldo y verificación posterior.

### Mapeo autorizado del esquema actual
| Campo | BN | Color |
|---|---|---|
| Número (solo lectura) | A | A |
| Identificación | B:E | B:E |
| Técnica | F:Y | F:AA |
| Plazo | Z | AB |
| Ficha | AA | AC |
| Neto | AB | AD |
| Bruto | AC | No existe |

Validar encabezados antes de usar coordenadas. No agregar columnas ni modificar Escáner o Resumen. El universo previsto es 14 filas por hoja, sujeto a validación del libro actual. No implica que todas estén vacías.
