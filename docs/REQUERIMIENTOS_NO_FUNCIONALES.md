# Requerimientos no funcionales

> **Vigencia:** la sección «Revisión vigente» al final de este documento prevalece sobre las disposiciones anteriores incompatibles. El texto inicial se conserva como antecedente de trazabilidad.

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
