# Arquitectura técnica

> **Vigencia:** la sección «Revisión vigente» al final de este documento prevalece sobre las disposiciones anteriores incompatibles. El texto inicial se conserva como antecedente de trazabilidad.

**Estado:** propuesta sin implementar. **Inspección del repositorio:** se encontraba vacío, sin commits ni archivos de código. No existen funciones actuales verificadas que puedan reutilizarse.

## Objetivo y alcance
Automatizar la lectura de requisitos pendientes y su aplicación segura en el libro Excel original compartido, conservando la evaluación documental bajo control humano. Operar solo con las hojas `ImpresorasBN` e `Impresora Color`, y escribir exclusivamente `Cumple` o `No cumple`. No modificar `Escáner`, `Resumen`, fórmulas ni evaluaciones manuales.

## Tecnologías

| Tecnología | Uso | Estado |
|---|---|---|
| Python | Orquestación y CLI | Acordado; código aún inexistente |
| `openpyxl` | Lectura de `.xlsx` | Acordado; no considerar su guardado como escritura concurrente segura |
| `json`, `pathlib`, `argparse` | Intercambio, rutas y comandos | Biblioteca estándar propuesta |
| OneDrive para Windows | Sincronización del Excel original | Ruta local; **sin asumir Graph API** |
| ChatGPT en esta conversación | Interpretación de documentación autorizada | Paso externo y manual, no una integración API |
| Mecanismo de escritura | Editar celdas preservando coautoría | **Pendiente de evaluación y prueba** |

## Componentes
1. **Extractor Python:** valida ruta, abre libro, identifica las dos hojas, proveedores/modelos, requisitos y celdas pendientes. Genera `pendientes.json`.
2. **Operador:** ejecuta comandos y decide qué archivos está autorizado a compartir; descarga `resultados.json`.
3. **Intérprete externo (ChatGPT):** analiza documentos autorizados, propone `Cumple`/`No cumple` con referencia comprobable; deja sin decisión los casos ambiguos.
4. **Validador Python:** coteja JSON con pendientes y libro actual; rechaza formatos, destinos y resultados inconsistentes.
5. **Adaptador de escritura aún no seleccionado:** solo aplica modificaciones cuando se demuestre compatible con edición concurrente. Si no es seguro, **no escribe**.
6. **Reporter:** presenta cantidades aplicadas, rechazadas, omitidas y pendientes de revisión.

## Flujo y diagrama Mermaid

~~~mermaid
flowchart TD
    A[Excel original sincronizado por OneDrive] -->|Lectura local| B[Python: extraer]
    B --> C[pendientes.json]
    C --> D[Usuario: comparte solo archivos autorizados]
    E[Ofertas técnicas autorizadas] --> D
    D --> F[ChatGPT: interpretar y justificar]
    F --> G[resultados.json]
    G --> H[Usuario descarga el archivo]
    H --> I[Python: validar contra el Excel actual]
    A --> I
    I --> J{¿Evidencia y escritura segura?}
    J -->|No| K[Cancelar escritura y reportar]
    J -->|Sí| L[Adaptador de escritura validado]
    L --> A
    A --> M[OneDrive sincroniza; revisión del coautor]
~~~

## Estructura planificada

~~~text
automatizacion_lectura_y_modificacion_impresoras/
├── README.md                     # Guía de uso, cuando se implemente
├── evaluador_impresoras.py        # Único script; funciones separadas
├── pendientes.json               # Generado; no versionar datos institucionales
├── resultados.json               # Descargado; no versionar datos institucionales
└── docs/
    ├── REQUERIMIENTOS_FUNCIONALES.md
    ├── REQUERIMIENTOS_NO_FUNCIONALES.md
    ├── CRITERIOS_DE_ACEPTACION.md
    └── ARQUITECTURA.md
~~~

**Nota:** solo los cuatro Markdown son objeto de esta tarea; los demás archivos son un diseño futuro, no se crearán ahora.

## Secuencia de lectura
1. Usuario configura ruta local del `.xlsx` sincronizado.
2. El comando planificado `python evaluador_impresoras.py extraer` comprueba que el archivo y las hojas estén disponibles.
3. Python interpreta el mapeo previamente confirmado; identifica requisitos técnicos y celdas vacías.
4. Exporta JSON con hoja, celda, proveedor/modelo, requisito y estado de origen, sin guardar el Excel.
5. El usuario adjunta el JSON y los documentos **solo si existe autorización institucional**.

## Secuencia de evaluación y escritura
1. ChatGPT interpreta las fichas, coteja el modelo y requisito y declara la fuente exacta o una revisión pendiente.
2. ChatGPT entrega `resultados.json`; el usuario lo descarga.
3. `python evaluador_impresoras.py aplicar` valida sintaxis, identidad, resultados y evidencia.
4. Python vuelve a leer el libro para asegurar que las celdas destino sigan vacías y coincidan con el contexto exportado.
5. Si el mecanismo de edición compartida no ha superado las pruebas, cancela toda escritura productiva.
6. En caso seguro, aplica solo valores permitidos, reporta modificaciones y el coautor verifica sincronización.

## OneDrive, integridad y concurrencia
La carpeta de OneDrive ofrece una **ruta local sincronizada**, no una transacción en la nube. `openpyxl.save()` puede reescribir un libro completo y afectar cambios concurrentes o características avanzadas. Comparar celdas antes de guardar no elimina por sí mismo una carrera entre lecturas y escrituras. Excel COM podría evaluarse si Excel de escritorio está instalado; Microsoft Graph también es alternativa bajo permisos institucionales, pero **ninguna se declara disponible ni segura**. Debe demostrarse en pruebas colaborativas antes de escritura real.

## Validaciones y manejo de errores

| Riesgo | Respuesta esperada |
|---|---|
| Ruta no válida o falta de permisos | Detener con explicación, sin cambios |
| Hoja o esquema desconocido | Detener hasta confirmar mapeo |
| JSON inválido o destino duplicado | Rechazar y reportar |
| Resultado diferente de `Cumple` o `No cumple` | Rechazar; pendiente no se escribe |
| Evidencia insuficiente o contradictoria | No escribir y pedir revisión humana |
| Celda modificada desde extracción | No sobrescribir; informar conflicto |
| Coautoría no comprobada | Bloquear escritura productiva |
| Sincronización fallida | Detener nuevas operaciones y verificar historial |
| Necesidad de revertir | Usar procedimiento/versionado institucional **probado** |

## Seguridad
- No transmitir automáticamente documentos a ChatGPT ni a plataformas externas.
- No publicar ofertas, JSON institucionales, contraseñas o rutas sensibles en GitHub.
- Usar libros de prueba antes de acceder a producción y verificar procedimiento de recuperación.
- Mantener revisión humana de todas las propuestas de evaluación.
- Respetar los permisos y políticas institucionales de tratamiento de archivos.

## Justificación
**KISS y YAGNI:** un script modular, dos comandos y JSON de intercambio son suficientes para el flujo propuesto. No se requiere base de datos, interfaz gráfica, servidor, IA local ni API de pago. **Protección del original:** la escritura se separa de la lectura y queda supeditada a pruebas de concurrencia. **Trazabilidad:** toda decisión debe poder verificarse contra documentación real.

## Pendientes de validación
1. Estructura exacta del Excel, mapeo de celdas y requisitos técnicos.
2. Reglas oficiales de evaluación y ausencia de evidencia.
3. Permiso para compartir documentación institucional en ChatGPT.
4. Método de escritura segura y comportamiento de coautoría en el entorno real.
5. Estrategia de recuperación y registro de evidencia.
6. Versión disponible de Python, permisos de Excel y dependencias aceptadas.

## Coherencia
RF-001 a RF-013 describen funciones; RNF-001 a RNF-019 definen atributos; CA-001 a CA-017 aportan verificaciones. Ningún componente se considera implementado hasta disponer de código y pruebas.

## Arquitectura vigente del MVP

La revisión sustituye el flujo de clasificación externa y el adaptador no seleccionado. Se mantiene un proceso local semiautomático: extracción documental manual o asistida autorizada, razonamiento determinista en Python y escritura segura mediante Excel COM. No se promete extracción autónoma de PDFs heterogéneos.

```mermaid
flowchart TD
 A[Excel original OneDrive] --> B[Extractor openpyxl]
 B --> C[pendientes.json]
 D[Anexos y fichas autorizados] --> E[Hechos documentales normalizados]
 C --> E
 E --> F[Motor Python de reglas]
 F --> G[resultados.json tipado]
 F --> H[Incidencias fuera de Excel]
 G --> I[Validación y revisión humana]
 A --> I
 I --> J[Respaldo y control de conflictos]
 J --> K[Excel COM por PowerShell]
 K --> A
 K --> L[Verificación posterior y registro local]
```

### Componentes y contratos
- evaluador_impresoras.py: CLI extraer, evaluar, validar, aplicar; lectura openpyxl, mapeo y validación, orquestación de COM por subprocess.
- reglas_evaluacion.py: funciones puras para condiciones AND, mínimos/máximos, rangos, unidades y equivalencias autorizadas; reglas versionadas. Salida técnica binaria con observación opcional; incidencia bloqueante separada cuando no existe decisión fundamentada.
- pendientes.json: esquema, huella, destinos vacíos e identidad original.
- hechos.json: oferta y modelo, valores normalizados, evidencia y localización, condiciones y política aplicable; sin asumir equivalencias.
- resultados.json: destino, tipo, valor, identidad original/final, evidencia, regla y causa. Identificación/plazo texto, precios números, técnica/ficha Cumple o No cumple.
- respaldo y registro local: copia verificada antes de escritura, decisiones y comprobación posterior. No versionar datos reales.

### Escritura
Validar encabezados, orden de oferta, identidad final del lote, tipos, destinos vacíos y evidencia. Coordinar ventana exclusiva, cerrar libros de coautores y sincronizar. Verificar hash y respaldo; abrir COM, comprobar solo lectura y revalidar destinos; escribir únicamente valores autorizados, guardar, cerrar y releer. No usar openpyxl.save en producción. COM no elimina carreras por sí mismo; bloquear ante conflicto y exigir prueba de recuperación y sincronización. No alterar estructura ni hojas ajenas.

### Estado y alcance
La conexión COM y la modificación estructural de Color fueron reportadas exitosas por el operador. La integración completa de reglas, identificación y anexos, y las pruebas de seguridad productiva siguen por verificar. La arquitectura no requiere servidor, base de datos, API de IA ni nuevas dependencias. El tratamiento oficial de falta de acreditación y excepciones debe confirmarse antes de activar reglas correspondientes.
