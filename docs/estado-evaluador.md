# Estado del evaluador local — 22 de diciembre de 2026

Versión 2.0, trabajo en curso. Los dos módulos conservan la lógica de extracción, reglas, validación, respaldo y escritura COM de los scripts originales.

## Configuración local (Windows / PowerShell)

Requiere Python 3.9 o superior, openpyxl y, para escribir, Microsoft Excel de escritorio en Windows.

```powershell
python -m pip install openpyxl
$env:EVALUADOR_ARCHIVO = "C:\ruta\local\archivo.xlsx"
python evaluador_impresoras.py extraer
```

También puede indicarse la ruta explícita: `python evaluador_impresoras.py extraer --archivo "C:\ruta\local\archivo.xlsx"`. El argumento prevalece sobre la variable de entorno. No guardar rutas personales en el repositorio.

El flujo es extraer, preparar los hechos con evidencia documental, evaluar y validar. La acción aplicar requiere confirmación expresa; no debe ejecutarse todavía en producción mientras el error descrito abajo siga pendiente.

## Incidencia pendiente

Se informó el error «Escritura no verificada» durante la verificación posterior a una escritura. Puede haber cambios ya guardados; no se ha confirmado la causa ni que las celdas escritas sean correctas. No repetir aplicar ni restaurar automáticamente un respaldo, pues podrían perderse cambios concurrentes.

Próximos pasos:
1. Consultar localmente el registro de la última aplicación (Registro_*.json), el respaldo verificado y el estado actual del Excel.
2. Comparar valores, tipos de datos, fórmulas y estructura sin modificar el original; identificar la diferencia exacta que activó la verificación.
3. Probar una corrección sobre un archivo sintético en Windows/Excel COM antes de autorizar cualquier nueva escritura.
4. Verificar sincronización y coordinar una ventana exclusiva de trabajo.

No se incluyen el Excel, registros reales, archivos de proveedores, hechos ni resultados. Mantenerlos fuera de Git. Este commit preserva el avance; no certifica el funcionamiento de la escritura COM.

## Actualización 27-12-2026 — punto de partida para el motor genérico

El último avance remoto comprobado antes de crear la nueva rama es test/laboratorio-bidlint, commit d22cb381950b2eee976e9ebb4b994866d77af8f7. Contiene íntegramente los avances de las otras ramas publicadas (comparación de ancestros: codespace +1, feature/integracion-bidlint +2, feature/evaluador-impresoras +3, docs/especificacion-inicial +17; ninguna por detrás). La última rama local informada por el operador fue test/laboratorio-bidlint; no es posible inspeccionar ahora su EC2 directamente. Se registró .venv/ sin seguimiento; también se creó localmente una prueba de motor, no presente en el árbol remoto. No importar archivos locales ni datos reales. La rama nueva feature/evaluacion-tecnica-eficiente se destina a documentación y desarrollo posterior.

| Elemento | Estado | Evidencia / siguiente paso |
|---|---|---|
| Problema y alcance genérico | Definidos | Evaluaciones formales basadas en evidencia; no adjudicación. |
| RF/RNF | Definidos para primer incremento; resto parcialmente definido | [RF](REQUERIMIENTOS_FUNCIONALES.md), [RNF](REQUERIMIENTOS_NO_FUNCIONALES.md) |
| Reglas y aceptación | Parcialmente definidos | [RN](REGLAS_DE_NEGOCIO.md), [CA](CRITERIOS_DE_ACEPTACION.md); confirmar política, alcance y grupos. |
| Modelo conceptual y arquitectura | Propuesta documentada | [arquitectura](ARQUITECTURA.md); modelo lógico/contratos genéricos pendientes. |
| Persistencia | Memoria/JSON temporal recomendados | Sin base de datos obligatoria; no historial. Validar uso real. |
| Implementación legado | Parcial | Scripts Python y 16 tests verdes reportados; COM inseguro sin validación. |
| Laboratorio Bidlint | Ejecutado parcialmente y analizado | [resultados y decisiones](LABORATORIO_Y_DECISIONES.md); casos muestran límites de extracción y comparación. |
| Core genérico y UI | Pendientes | No confundir prototipos, experimentos y pruebas con software integrado. |
| Pruebas E2E y producción | Pendientes | No habilitar escritura original ni garantizar que procesa cualquier documento. |

### Plan incremental de desarrollo (no ejecutado en esta actualización)

1. **Siguiente actividad: normalización de unidades (RF-030).** Confirmar catálogo y CA, guardar las tres regresiones rojas como tests con nombres. Crear prototipo pequeño, por ejemplo laboratorio_bidlint/conversor_unidades.py, usando Python estándar y numero, sin editar la instalación de Bidlint ni reemplazar normalizar hasta validación. Construir familia/factor, alias explícitos, validación y cálculo; verificar CA-U y CNF-U, después integrar con ambos consumidores conservando firma. Posible archivo de tests tests/test_normalizacion_unidades.py; nombres propuestos, aún no existen.
2. Generalizar tipos, operadores, condiciones AND/OR y reglas de evidencia desde el código existente, con contratos y pruebas. Confirmar semántica de agrupación y política antes de calcular resultados definitivos.
3. Adaptador de extracción PDF: candidatos con página, texto y coordenadas cuando disponibles; comparar bibliotecas y validar corpus diverso, duplicados, modelo, opcionales y privacidad. Investigar OCR solo si se necesita. No tocar código de terceros.
4. Conectar investigación web opcional y admisible, con límite/caché y trazabilidad. Validar fuentes reales sin datos confidenciales.
5. Importación dinámica y agregación por requisito; ranking simple y elegibilidad. Verificar contra pautas y ampliar corpus.
6. Exportación nueva/copia Excel y vista previa; interfaz mínima tras estabilizar contratos del core.
7. Solo si se requiere modificar el Excel original: investigar error de escritura no verificada del legado, pruebas de integridad/concurrencia/recuperación en Windows con libro sintético y aprobación institucional.

En cada etapa: pruebas antes/después, salida reproducible, sin cambios en main, evidencia trazable y sin IA ni tokens. No se prometen porcentajes de automatización hasta medir corpus representativo.
