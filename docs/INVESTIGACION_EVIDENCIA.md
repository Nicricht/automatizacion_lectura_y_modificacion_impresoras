# Investigación de evidencia, versión experimental (23-12-2026)

La rama incorpora `investigacion_evidencia.py`, un módulo **solo de lectura y reporte**. No altera `evaluador_impresoras.py`, `reglas_evaluacion.py`, `main` ni el Excel. El evaluador v2 sigue siendo el motor principal, y la escritura productiva continúa **bloqueada** hasta resolver el error de verificación COM y aprobar pruebas de sincronización.

## Alcance comprobable

- Clasifica separadamente `estado_evidencia` (`Cumple`, `No cumple`, `No acreditado`, `Revisión manual`) y `decision_excel` (`Cumple`, `No cumple` o `null`).
- Calcula cada criterio mediante las reglas ya definidas, con valores tipados y conversiones existentes.
- Rechaza fuentes del modelo incorrecto, URLs web sin HTTPS, fragmentos sin localización y unidades incompatibles.
- Distingue accesorios opcionales sin inclusión acreditada y detecta resultados contradictorios.
- Registra el detalle por condición, fragmento y fuente en JSON local ignorado por Git.
- El módulo de clasificación no hace búsquedas por sí solo. El nuevo `buscar_especificaciones.py` descubre páginas públicas mediante Bing RSS y obtiene fragmentos candidatos del dominio oficial indicado; no acredita requisitos automáticamente.
- No transforma la ausencia de evidencia en incumplimiento técnico. `--politica-ausencia` permite emitir `No cumple` por falta de acreditación **solo si la política institucional correspondiente está aprobada**.

## Ejecución

Instalar la dependencia ya existente para el proyecto: `python -m pip install openpyxl`. Luego crear `investigacion_entrada.json` **en local**, por ejemplo:

```json
{
  "casos": [
    {
      "hoja": "ImpresorasBN",
      "columna": "J",
      "modelo": "MODELO-DE-PRUEBA",
      "evidencias": [
        {
          "criterio": "ram_gb",
          "estado": "dato",
          "valor": 2,
          "unidad": "GB",
          "tipo": "ficha_adjunta",
          "modelo": "MODELO-DE-PRUEBA",
          "archivo": "ficha-local.pdf",
          "localizacion": "página 2",
          "fragmento": "Memoria RAM: 2 GB",
          "opcional": false
        }
      ]
    }
  ]
}
```

```powershell
python investigacion_evidencia.py investigacion_entrada.json
```

El resultado se guarda en `investigacion_resultados.json`, sin tocar el Excel. El ejemplo es **sintético**, no una especificación real de impresora.

## Límites importantes

1. Los scripts aún no convierten PDFs automáticamente en hechos ni unen por sí solos los candidatos web con las condiciones de `hechos.json`. La búsqueda web depende de un servicio público sin garantía de disponibilidad y no debe considerarse una verificación documental.
2. La coincidencia del modelo elimina espacios y signos, pero no verifica equivalencia de SKU regional o configuración: si el documento carece de código exacto o mezcla variantes, debe tratarse como revisión manual.
3. Las pruebas de integración COM, OneDrive y coincidencia documental de ofertas reales siguen pendientes.
4. Para una evaluación completa, cada oferta/criterio debe estar representado en `casos`; este módulo no crea automáticamente casos desde `pendientes.json`.
5. La conclusión `No cumple` por ausencia requiere política específica aprobada y no equivale a probar que el hardware carece de la función.

## Puerta de producción

No ejecutar `aplicar --produccion` sobre OneDrive hasta comprobar en un libro sintético CA-009/010/011/012/016/017 y el error anterior de «Escritura no verificada». Nunca restaurar automáticamente archivos compartidos ni alterar evaluaciones existentes.

## Búsqueda y reporte completo (nuevos módulos)

La búsqueda transmite únicamente marca, modelo y requisito públicos. No transmite RUT, empresas oferentes, Excel ni anexos.

```powershell
python buscar_especificaciones.py --marca Canon --modelo "MODELO-PRUEBA" --requisito "memoria RAM" --dominio canon.com
python evaluador_impresoras.py extraer
python reporte_integral.py
```

El primer comando intenta hallar páginas oficiales públicas y escribe `investigacion_cache.json`. Sus resultados son **candidatos no acreditados**. El segundo comando es el extractor existente, que necesita la ruta del Excel configurada y solo lee. El tercero crea `reporte_integral.json`, con una entrada por celda en `pendientes.json`. Para procesar evidencias verificadas, usar `--evidencias investigacion_entrada.json` con un objeto cuyas claves sean IDs de celdas y cuyos valores sean listas de evidencias normalizadas.

La búsqueda en vivo todavía no tiene pruebas externas reproducibles en el entorno de desarrollo. Una respuesta de búsqueda vacía o bloqueada no demuestra que el fabricante no publique información. Los PDFs y su paginación requieren una etapa de extracción local adicional.

**No hay escritura automática de los resultados en el Excel**. Esa función continúa bajo la puerta de seguridad existente y el error de verificación reportado.

## Revisión 27-12-2026 — extracción, acreditación y búsqueda sin IA

La fuente de datos no es el mismo concepto que una decisión. El pipeline objetivo recupera primero hechos/caché; después texto local, etiquetas/alias, estructura de tabla y expresiones regulares estrictas; normaliza y contrasta; solo si falta evidencia y está permitido busca información pública. No se enviarán documentos a LLM ni se usarán embeddings de modelos. Una extracción fallida no demuestra que el dato no exista; mantener fragmentos candidatos, investigar de forma acotada o registrar incidencia.

Criterios de admisión: tipo y autoridad de fuente, identidad exacta de marca/modelo/SKU/región, configuración ofertada, carácter estándar/opcional, inclusión, característica explícita, valor/unidad, página/URL/fragmento, contradicciones y política aplicable. La página de fabricante puede acreditar una característica estándar del modelo/configuración exactos cuando la política lo admite, pero no una opción contratada, garantía de proveedor, plazo o precio que no figure en la oferta. El software verifica estructura y reglas; las bases y excepciones deben aprobarse por responsable humano. Marcar un candidato como oficial no verifica por sí solo su autoridad.

Orden: ficha oficial adjunta → documentación proveedor → manual oficial web → sitio oficial → distribuidor autorizado → otras fuentes admisibles con limitaciones. No reemplazar evidencia contradictoria con la primera fuente de mayor prioridad: conservar ambas, resolver contexto/configuración y, si persiste, revisión. Cachear por identidad exacta, requisito, alcance y versión de fuente/regla; invalidar ante cambio relevante. Definir límites de búsqueda por requisito y distinguir error de red, dato no encontrado, documento no legible y evidencia no admisible. No inventar evidencia ni activar rechazo por ausencia sin política aprobada. Ver [reglas](REGLAS_DE_NEGOCIO.md).

Caso real 19: el enlace original del [laboratorio](../laboratorio_bidlint/19_ficha_real/FUENTE.md) devolvió 404; la ejecución local usó https://content.etilize.com/Additional-pdf1/1079977206.pdf . La copia obtenida tenía **una página física** (índice Python 0), con modelo HL-L2405W y datos 64 MB / dúplex automático No. No afirmar que la URL espejo sea dominio oficial del fabricante ni que corresponda a una oferta chilena. La referencia histórica a página 2 correspondía a otra edición prevista; para el PDF efectivamente probado usar página 1 y comprobar versión antes de reutilizar. No modificar archivos fuera de docs en esta actualización. Fuente y causa técnica en [laboratorio](LABORATORIO_Y_DECISIONES.md).
