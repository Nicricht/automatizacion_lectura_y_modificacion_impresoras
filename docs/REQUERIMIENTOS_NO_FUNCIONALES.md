# Requerimientos no funcionales

> **Vigencia:** la revisión fechada 27-12-2026 prevalece para el nuevo motor genérico; las secciones anteriores conservan el diseño histórico y las obligaciones de seguridad del adaptador Excel legado. No se consideran ya implementadas las propuestas nuevas.

## Antecedente histórico — especificación inicial

**Estado:** requisitos de calidad propuestos para el MVP; pendientes de pruebas reales. No se encontró código en el repositorio. Las mediciones de rendimiento deben basarse en el volumen real antes de fijar umbrales.

| ID | Categoría | Requisito verificable | Cómo comprobarlo |
|---|---|---|---|
| RNF-001 | Rendimiento | La extracción debe finalizar e informar su resultado sin bloquear indefinidamente la sesión. | Medir ejecución con libro de prueba representativo; registrar línea de base. |
| RNF-002 | Eficiencia | No exportar ni procesar como pendientes celdas ya evaluadas. | Comparar JSON con celdas del libro. |
| RNF-003 | Confidencialidad | El programa no transmitirá documentos automáticamente a ChatGPT ni a otros servicios externos. | Inspección de código y ejecución controlada. |
| RNF-004 | Seguridad | No incluir credenciales, archivos institucionales, JSON con información real ni rutas privadas en commits públicos. | Revisar repositorio y archivos antes de publicar. |
| RNF-005 | Integridad | Preservar los resultados manuales, datos y fórmulas ya existentes. | Comparación de valores y fórmulas antes/después. |
| RNF-006 | Integridad | Conservar todas las hojas, estructura y formato; cambiar únicamente las celdas de evaluación autorizadas. | Comparación estructural y revisión visual en Excel. |
| RNF-007 | Calidad de datos | Escribir solo `Cumple` o `No cumple` cuando exista correspondencia y evidencia suficiente. | Prueba de entradas válidas, inválidas y sin evidencia. |
| RNF-008 | Compatibilidad | Leer archivos `.xlsx` en ruta local sincronizada mediante OneDrive sin exigir OneDrive API. | Ensayo con carpeta OneDrive del entorno. |
| RNF-009 | Concurrencia | No habilitar escritura productiva sin demostrar protección frente a cambios simultáneos de otros coautores. | Prueba de dos usuarios e historial de versiones. |
| RNF-010 | Mantenibilidad | Separar lógicamente extracción, importación, validación y aplicación, aunque se use un único script. | Revisión de estructura y funciones. |
| RNF-011 | Mantenibilidad | Usar bibliotecas estándar y `openpyxl` para lectura; incorporar otras dependencias solo cuando sean necesarias. | Inspección de dependencias. |
| RNF-012 | Usabilidad | Ofrecer comandos `extraer` y `aplicar` con mensajes de error claros, sin editar código entre ejecuciones. | Prueba de ejecución guiada. |
| RNF-013 | Confiabilidad | Ante ruta, hoja o JSON inválido, el sistema debe detenerse sin modificar el original. | Pruebas negativas y comparación del libro. |
| RNF-014 | Confiabilidad | La reejecución no debe sobrescribir valores ya presentes. | Ejecutar dos veces el mismo lote. |
| RNF-015 | Portabilidad | Configurar rutas sin nombres de usuario Windows fijos en el código. | Ejecutar en rutas distintas. |
| RNF-016 | Recursos | No exigir servidor, base de datos, modelo local de IA ni proceso residente. | Revisión de instalación y arquitectura. |
| RNF-017 | Instalación | Documentar versión compatible de Python, dependencias, configuración y comandos cuando se implementen. | Instalación en entorno de prueba limpio. |
| RNF-018 | Trazabilidad | Todo resultado debe corresponder a equipo, requisito, celda y referencia documental comprobable. | Auditoría de muestras de JSON. |
| RNF-019 | Recuperabilidad | Debe verificarse un mecanismo autorizado de versión anterior o restauración del libro antes de escritura productiva. | Ensayo de recuperación en archivo de prueba. |

## Restricciones y riesgos
- **OneDrive no equivale a una API:** disponer de una carpeta sincronizada no concede capacidades de edición remota transaccional.
- **`openpyxl` no proporciona coautoría segura:** guardar el libro completo podría sobrescribir modificaciones de otras personas o afectar características avanzadas.
- **Excel COM** y **Microsoft Graph** son alternativas **a evaluar**, no integraciones confirmadas. Ninguna se considera segura sin pruebas.
- **ChatGPT puede equivocarse** y el intercambio documental requiere autorización institucional; no sustituye la revisión técnica.
- No se establecen máximos arbitrarios de segundos, memoria o volumen hasta medir en datos representativos.

## Condición de conformidad
Cada requisito se considera satisfecho solo si su verificación se ejecuta con éxito. La escritura sobre el original se mantiene deshabilitada conceptualmente hasta aprobar pruebas de integridad, concurrencia y recuperación.

## Revisión vigente

- RNF-002/006: limitar cambios a todos los campos autorizados vacíos del registro, no solo técnicos; conservar estructura, formatos, fórmulas y validaciones.
- RNF-007: validar por tipo de columna: identificación y plazo como texto, precios como números finitos no negativos, evaluación técnica y ficha como Cumple o No cumple con observación documentada opcional. No escribir Pendiente. Incidencias sin decisión se reportan fuera del Excel.
- RNF-009: Excel COM no garantiza coautoría segura. Exigir ventana exclusiva coordinada, cierre de Excel por los coautores, sincronización, comprobación de solo lectura y huella antes de guardar; bloquear ante conflicto. Probar recuperación y sincronización.
- RNF-010/011/012: separar extracción, normalización, motor determinista, validación y escritura; Python estándar, openpyxl para lectura y PowerShell/Excel COM para escritura. CLI extraer, evaluar, validar y aplicar; sin API de IA ni dependencias nuevas innecesarias.
- RNF-015: ruta configurable; escritura requiere Windows y Excel de escritorio, no se promete portabilidad multiplataforma de COM.
- RNF-018/019: trazabilidad de hechos, reglas, causas (incumplimiento técnico o falta de acreditación), respaldo con hash y registro local posterior.
- RNF-020 Determinismo: mismos hechos y versión de reglas producen iguales resultados; comprobar con pruebas unitarias.
- RNF-021 Calidad: rechazar equivalencias no justificadas, unidades incompatibles, hechos contradictorios y valores de texto que puedan interpretarse como fórmulas.
- RNF-022 Simplicidad: no servidor, base de datos ni interfaz adicional; reutilizar scripts existentes. No afirmar rendimiento sin medición.

La extracción y escritura estructural COM han sido reportadas como ejecutadas localmente; esto no acredita la prueba integral del evaluador ni la seguridad de coautoría.

## Revisión 27-12-2026 — calidad del nuevo motor

**Máxima efectividad + mínima complejidad + mínimo consumo de recursos + independencia de inteligencia artificial.** La restricción de no interfaz de RNF-022 se mantiene para el núcleo y CLI legado, no prohíbe la interfaz ligera posterior acordada.

| ID | Requisito no funcional | Verificación |
|---|---|---|
| RNF-023 | Cero tokens, sin LLM ni modelos IA en ejecución, sin GPU dedicada, sin servicios de pago obligatorios; operar localmente sin red para evaluación de evidencia disponible. | Inspección de dependencias y prueba offline. La investigación web autorizada es una etapa separada y opcional. |
| RNF-024 | KISS, YAGNI, DRY: reutilizar código, dependencias mínimas, no base de datos/servidor obligatorios ni historial persistente. | Revisión de diseño y dependencias. |
| RNF-025 | Exactitud antes que cobertura: no aceptar un falso Cumple, no inventar valores, conservar causa, evidencia, versión de regla, modelo y configuración. | Pautas de laboratorio y pruebas negativas. |
| RNF-026 | Mismo conjunto de hechos/política y versión → mismos resultados, inclusive orden estable para empates sin jerarquía técnica inventada. | Repetición; auditoría de resultado. |
| RNF-027 | Medir tiempo real, RSS máxima y exactitud por escenario con hardware/versión iguales; no extrapolar mediciones aisladas. | Protocolo en [laboratorio y decisiones](LABORATORIO_Y_DECISIONES.md). |
| RNF-028 | Proteger información institucional: no publicar ofertas reales ni rutas; consultas web solo con campos públicos autorizados; exportar a archivo nuevo por defecto. | Prueba con datos sintéticos, revisión de salida, permisos y Git. |
| RNF-029 | Motor portable y reutilizable por categoría, sin referencias a columnas fijas ni COM; COM permanece específico de Windows/Excel para el legado. | Pruebas de core en Linux y Windows; integración separada. |

### RNF-U — calidad del incremento RF-030

Los límites numéricos siguientes son **objetivos propuestos de aceptación**, no resultados ya demostrados.

| ID | Condición verificable |
|---|---|
| RNF-U01 | Mediana ≤ 0,10 s para 10 000 conversiones MHz→GHz, cinco procesos completos en el mismo EC2/base comparable (incluye arranque). |
| RNF-U02 | RSS máxima ≤ 20 MiB en cada una de esas cinco ejecuciones; registrar entorno y método. |
| RNF-U03 | Sin dependencias nuevas para el conversor; biblioteca estándar y código existente. |
| RNF-U04 | Cero tokens y sin IA; RNF-U05: cero servicios pagados obligatorios. |
| RNF-U06 | Sin red ni GPU para convertir. |
| RNF-U07 | Separar catálogo, aliases y algoritmo, sin duplicar factores por pares. |
| RNF-U08 | Añadir unidades autorizadas mediante catálogo, sin cambiar algoritmo general. |
| RNF-U09 | Determinismo; RNF-U10: precisión verificada con tolerancia explícita y sin redondeo arbitrario. |
| RNF-U11 | No leer/escribir Excel, PDF ni archivos de oferta durante conversión. |
| RNF-U12 | Verificar Python 3.12 Ubuntu (entorno observado) y Windows; no subir sin necesidad el mínimo histórico Python 3.9, compatibilidad a probar. |
| RNF-U13 | Mantener las 16 pruebas preexistentes en verde. |
| RNF-U14 | Trabajar en rama independiente, cambios acotados, no main. |
| RNF-U15 | Evitar sobreingeniería: sin Pint obligatorio, servidor o persistencia para un cálculo puro. |
