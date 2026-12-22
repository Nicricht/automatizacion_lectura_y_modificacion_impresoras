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
