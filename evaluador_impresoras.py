"""Evaluador local v2. Python >= 3.9; openpyxl; escritura Windows/Excel COM."""
import argparse
import hashlib
import json
import math
import os
import shutil
import subprocess
import tempfile
from datetime import datetime
from pathlib import Path
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
from reglas_evaluacion import (REGLAS, VERSION, AUSENCIA_RECHAZA, Incidencia,
    texto, evidencia, mensaje_seguro, unidad_esperada, evaluar_tecnico, evaluar_campo)

BASE = Path(__file__).resolve().parent
EXCEL = os.environ.get("EVALUADOR_ARCHIVO")
PENDIENTES = BASE / "pendientes.json"
HECHOS = BASE / "hechos.json"
RESULTADOS = BASE / "resultados.json"
HOJAS = {"ImpresorasBN": (25, 29), "Impresora Color": (27, 30)}
IDENT = ("empresa", "rut", "marca", "modelo")
# Copia únicamente los encabezados comprobados; no incluye datos de oferentes.
ENCABEZADOS = {'ImpresorasBN': ['N°',
                  'Empresa',
                  'Rut',
                  'Marca',
                  'Modelo',
                  'Tipo: Multifuncional láser monocromática B/N',
                  'Funciones Principales: Impresión, copiado, escaneo',
                  'Panel de Operación: Panel táctil en color, WVGA, LCD TFT de 5" como mínimo.',
                  'Sistema procesamiento de imágenes: Dos procesadores compartidos',
                  'Memoria: RAM de 1.0 GB como mínimo',
                  'Conexión de Interfaz de red:1000Base-T/100Base-TX/10-Base-T, LAN inalámbrica (IEEE 802.11 '
                  'b/g/n), NFC, Conexión Wi-Fi Direct.',
                  'Conectividad: USB',
                  'Bandeja: una bandeja de papel',
                  'Tamaño de materiales aceptados:  Casete: Carta, Legal, Mediacarta, Executive',
                  'Alimentador manual múltiple: Carta, Legal, Mediacarta, Executive, Tamaño personalizado ( '
                  'de 3” x 5” a 8 ½” x 14”), Sobres ( C5/DL/COM-10/Monarch).',
                  'Especificaciones de impresión\nResolución de impresión (ppp): 600 x 600 DPI como mínimo',
                  'Especificaciones de escaneo\n'
                  'Especificaciones de escaneo: Capacidad de papel del alimentador de documentos: Hasta 100 '
                  'hojas (Bond de 20 lb)',
                  'Tipo: Alimentador automático de documentos a dos caras.',
                  'Resolución de escaneo (ppp):  Hasta 600 x 600 mínimo',
                  'Software utilitario de escaneo en red: El equipo deberá incluir software utilitario, '
                  'ScanGear MF o equivalente técnico',
                  'Velocidad de copiado/impresión (B y N/Color)Carta: Hasta 45 ppm\nLegal: Hasta 36 ppm',
                  'Energía\nConsumo máximo de energía\t\t: Máximo 1.500 W.',
                  'Certificación ENERGY STAR',
                  'Certificación Oro de EPEAT',
                  'Garantia 12 meses',
                  'Anexo N°4: Plazo de entrega',
                  'Anexo N°5: Ficha descriptiva ',
                  'Anexo N°6: Oferta Econimica Precio Neto',
                  'Anexo N°6: Oferta Econimica Precio Bruto'],
 'Impresora Color': ['N°',
                     'Empresa',
                     'Rut',
                     'Marca',
                     'Modelo',
                     'Tipo: Multifuncional láser en color',
                     'Funciones Principales: Funciones de Impresión, copiado, escaneo, envío, Almacenamiento '
                     'y Fax',
                     'Panel de Operación: Panel táctil en color, WSVGA, LCD TFT de\n10.1", como mínimo',
                     'Sistema procesamiento de imagenes: Procesador de doble nucleo de 1.8 GHz como minimo',
                     'Memoria: RAM de 3 GB como minimo',
                     'Disco duro: Desde 256 GB',
                     'Conexión de Interfaz de red:1000Base-T/100Base- TX/10Base-T, LAN\n'
                     'inalámbrica (IEEE 802.11 b/g/n)',
                     'Conexion USB',
                     'Bandeja de papel: Una bandeja',
                     'Tamano estandar: Legal, Carta, Executive, Media carta',
                     'Tamaño personalizado: De 3 7/8" x 5 7/8" a 8 1/2" x 14" (de 98.0 x 148.0\n'
                     'mm a 216.0 x 355.6 mm)',
                     'Sobres: COM10 Num. 10, Monarch, DL, ISO-C5. Tamano personalizado: De 3 7/8" x 5 7/8" a '
                     '8 1/2" x 14" (98 x 148 mm a 216 x 355.6 mm)',
                     'Especificaciones de impresion: Resolucion de impresion (ppp): 600 x 600 como minimo',
                     'Capacidad de papel del alimentador de documentos: Hasta 100 hojas (Bond de 20 lb)',
                     'Tipo de alimentador de documentos: ADF automatico a dos caras',
                     'Software utilitario de escaneo en red: ScanGear MF equivalente técnico',
                     'Resolución de escaneo (ppp):  Hasta 600 x 600',
                     'Velocidad de copiado/impresion: Carta: Hasta 35 ppm. Legal: Hasta 70 ppm',
                     'Energía\nConsumo máximo de energía\t\t: Máximo 1.500 W.',
                     'Certificación ENERGY STAR',
                     'Certificación Oro de EPEAT',
                     'Garantia: 12 meses mínimo',
                     'Anexo N°4: Plazo de entrega',
                     'Anexo N°5: Ficha descriptiva ',
                     'Anexo N°6: Oferta Econimica Precio Neto']}

def hash_archivo(ruta):
    with ruta.open("rb") as f:
        h = hashlib.sha256()
        for bloque in iter(lambda: f.read(1024 * 1024), b""):
            h.update(bloque)
    return h.hexdigest()

def guardar_json(ruta, datos):
    # Escritura atómica de JSON local, no del Excel productivo.
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=ruta.parent,
                                     delete=False) as f:
        provisional = Path(f.name)
        try:
            json.dump(datos, f, ensure_ascii=False, indent=2, allow_nan=False)
        except Exception:
            f.close()
            provisional.unlink(missing_ok=True)
            raise
    try:
        provisional.replace(ruta)
    finally:
        provisional.unlink(missing_ok=True)

def leer_json(ruta):
    def sin_duplicados(pares):
        d = {}
        for k, v in pares:
            if k in d:
                raise ValueError(f"Clave JSON duplicada: {k}")
            d[k] = v
        return d
    def invalido(v):
        raise ValueError(f"Constante JSON inválida: {v}")
    return json.loads(ruta.read_text(encoding="utf-8-sig"),
                      object_pairs_hook=sin_duplicados, parse_constant=invalido)

def canon(v):
    return " ".join(texto(v).split()).casefold()

def clase(col, fin):
    if 2 <= col <= 5:
        return IDENT[col-2]
    if col <= fin:
        return "tecnico"
    if col == fin+1:
        return "plazo"
    if col == fin+2:
        return "ficha"
    return "precio"

def inspeccionar(ruta):
    pendientes, filas, encabezados = {}, {}, {}
    libro = load_workbook(ruta, read_only=True, data_only=False)
    try:
        for nombre, (fin, limite) in HOJAS.items():
            hoja = libro[nombre]
            encabezado = [c.value for c in next(hoja.iter_rows(
                min_row=1, max_row=1, max_col=limite))]
            if list(map(canon, encabezado)) != list(map(canon, ENCABEZADOS[nombre])):
                diferencias = [get_column_letter(i) for i,(a,b) in
                    enumerate(zip(encabezado, ENCABEZADOS[nombre]),1) if canon(a)!=canon(b)]
                raise ValueError(f"Encabezado distinto en {nombre}: {diferencias}. Verificar requisitos antes de continuar.")
            # No aceptar una oferta adicional sin ajustar el alcance explícito.
            for r in hoja.iter_rows(min_row=16, max_col=1, values_only=True):
                if r[0] is not None:
                    raise ValueError(f"Fila adicional numerada o con contenido en {nombre}")
            encabezados[nombre] = encabezado
            for fila, celdas in enumerate(hoja.iter_rows(min_row=2,max_row=15,max_col=limite),2):
                identidad = [texto(c.value) for c in celdas[:5]]
                if identidad[0] != str(fila-1) or any(c.data_type=="f" for c in celdas[:5]):
                    raise ValueError(f"Número o identidad inesperados: {nombre} fila {fila}")
                filas[f"{nombre}!{fila-1}"] = {
                    "hoja":nombre,"fila":fila,"numero":fila-1,
                    "identidad": dict(zip(IDENT,identidad[1:])),
                }
                for col in range(2, limite+1):
                    c = celdas[col-1]
                    if c.value is not None:  # incluso una fórmula que devuelve vacío se conserva
                        continue
                    letra = get_column_letter(col)
                    id_ = f"{nombre}!{letra}{fila}"
                    tipo = clase(col,fin)
                    p = {"id":id_,"hoja":nombre,"fila":fila,"numero":fila-1,
                         "columna":col,"celda":f"{letra}{fila}","tipo":tipo,
                         "requisito":encabezado[col-1],"identidad_original":identidad,
                         "estado_actual":None}
                    if tipo == "tecnico":
                        p["condiciones"] = {
                            k:{"operador":op,"objetivo":v,
                               "unidad":unidad_esperada(k),
                               "rechazo_por_ausencia_confirmado":(nombre,letra,k) in AUSENCIA_RECHAZA}
                            for k,(op,v) in REGLAS[nombre][letra].items()}
                    pendientes[id_] = p
    finally:
        libro.close()
    return pendientes, filas, encabezados

def extraer(ruta):
    antes = hash_archivo(ruta)
    p, filas, enc = inspeccionar(ruta)
    if hash_archivo(ruta) != antes:
        raise ValueError("El Excel cambió durante la lectura")
    datos = {"version":VERSION,"libro":ruta.name,"hash_extraccion":antes,
             "encabezados":enc,"filas":list(filas.values()),"pendientes":list(p.values())}
    guardar_json(PENDIENTES,datos)
    for n in HOJAS:
        print(f"{n}: {sum(i['hoja']==n for i in p.values())} celdas vacías")
    print(f"Total: {len(p)}; generado: {PENDIENTES.name}")
    return datos

def identidad_canon(k,v):
    if k=="rut":
        return canon(v).replace(".","").replace(" ","")
    return canon(v)

def verificar_origen(ruta):
    origen = leer_json(PENDIENTES)
    actual = hash_archivo(ruta)
    if origen["version"]!=VERSION or origen["libro"]!=ruta.name or origen["hash_extraccion"]!=actual:
        raise ValueError("Extracción antigua o de otro libro: vuelve a extraer y vincular los hechos.")
    p, filas, enc = inspeccionar(ruta)
    if (origen["encabezados"]!=enc or origen["pendientes"]!=list(p.values())
        or origen["filas"]!=list(filas.values()) or hash_archivo(ruta)!=actual):
        raise ValueError("El esquema, los destinos o el libro cambiaron")
    return origen,p,filas

def construir_resultados(ruta, confirmar_reglas=False):
    origen, p, filas = verificar_origen(ruta)
    h = leer_json(HECHOS)
    if h["hash_extraccion"]!=origen["hash_extraccion"]:
        raise ValueError("Hechos vinculados a otra extracción")
    if not isinstance(h["ofertas"],list) or not h["ofertas"]:
        raise ValueError("Se requiere una lista no vacía de ofertas")
    cambios, incidencias, vistos = [],[],set()
    for oferta in h["ofertas"]:
        hoja, numero = oferta["hoja"], oferta["numero"]
        if type(numero) is not int:
            raise ValueError("Número de oferta debe ser entero")
        clave = f"{hoja}!{numero}"
        if clave in vistos or clave not in filas:
            raise ValueError(f"Oferta duplicada o no autorizada: {clave}")
        vistos.add(clave)
        asociacion = evidencia(oferta)
        identidad = oferta["identidad"]
        if set(identidad)!=set(IDENT):
            raise ValueError(f"Identidad incompleta: {clave}")
        for k,v in identidad.items():
            mensaje_seguro(v)
            original = filas[clave]["identidad"][k]
            if original and identidad_canon(k,v)!=identidad_canon(k,original):
                raise ValueError(f"Identidad no coincide con Excel: {clave}/{k}")
        campos = oferta["campos"]
        if not isinstance(campos,dict) or not campos:
            raise ValueError("Oferta sin campos")
        fila = filas[clave]["fila"]
        final = dict(filas[clave]["identidad"])
        grupo = []
        def registrar(destino, valor, detalle):
            grupo.append({**destino,"valor":valor,"detalle":detalle,
                          "evidencia_asociacion":asociacion})
        # Validar destinos antes de procesar; identificación primero.
        destinos = []
        for celda, hecho in campos.items():
            id_ = f"{hoja}!{celda}"
            d = p.get(id_)
            if not d or d["fila"]!=fila:
                raise ValueError(f"Destino no autorizado, ocupado o de otra oferta: {id_}")
            destinos.append((d,hecho))
        for d,f in sorted(destinos,key=lambda x:x[0]["columna"]):
            t = d["tipo"]
            try:
                if t=="tecnico":
                    if any(not texto(final[k]) or canon(final[k]).startswith("no cumple") for k in IDENT):
                        raise Incidencia("Identificación completa del equipo no acreditada")
                    letra = get_column_letter(d["columna"])
                    valor, detalle = evaluar_tecnico(hoja,letra,f["condiciones"],
                                                   confirmar_reglas,f.get("observacion",""))
                else:
                    valor = evaluar_campo(t,f,confirmar_reglas)
                    detalle = f
                    if t in IDENT:
                        if identidad_canon(t,valor)!=identidad_canon(t,identidad[t]):
                            raise ValueError(f"Dato de identificación inconsistente: {d['id']}")
                        final[t]=valor
                    elif not final["empresa"] or not final["rut"]:
                        raise Incidencia("Empresa/RUT no acreditados")
                registrar(d,valor,detalle)
            except Incidencia as e:
                incidencias.append({"id":d["id"],"motivo":str(e),"hechos":f})
        # Una fila nunca queda asociada a un modelo distinto del revisado.
        for k,v in final.items():
            if v and identidad_canon(k,v)!=identidad_canon(k,identidad[k]):
                raise ValueError(f"Identidad final inconsistente: {clave}")
        for cambio in grupo:
            cambio["identidad_final"] = [str(numero)]+[final[k] for k in IDENT]
        cambios.extend(grupo)
    if hash_archivo(ruta)!=origen["hash_extraccion"]:
        raise ValueError("El Excel cambió durante la evaluación")
    return {"version":VERSION,"hash_extraccion":origen["hash_extraccion"],
            "confirmar_reglas":confirmar_reglas,"cambios":cambios,"incidencias":incidencias}

def evaluar(ruta, confirmar_reglas):
    r = construir_resultados(ruta, confirmar_reglas)
    guardar_json(RESULTADOS,r)
    print(f"Resultados: {len(r['cambios'])}; incidencias: {len(r['incidencias'])}")
    for i in r["incidencias"]:
        print(f"INCIDENCIA {i['id']}: {i['motivo']}")
    print(f"Generado: {RESULTADOS.name}. Excel intacto.")
    return r

def validar(ruta, confirmar_reglas=False):
    r = construir_resultados(ruta, confirmar_reglas)
    if leer_json(RESULTADOS)!=r:
        raise ValueError("Resultados alterados, desactualizados o política diferente; ejecuta evaluar.")
    print(f"Resultados válidos: {len(r['cambios'])}; incidencias sin escritura: {len(r['incidencias'])}")
    return r, r["hash_extraccion"]

# Reutiliza la estrategia COM del script original; PowerShell recibe JSON por
# archivo temporal (no mediante argumentos ni variables de tamaño limitado).
COM = r"""
$ErrorActionPreference = 'Stop'
$archivo = $env:EVALUADOR_EXCEL
$hashEsperado = $env:EVALUADOR_HASH
function VerificarHash {
    if ((Get-FileHash -LiteralPath $archivo).Hash -ne $hashEsperado) {
        throw "El archivo cambio; detener"
    }
}
VerificarHash
$cambios = ConvertFrom-Json -InputObject (Get-Content -LiteralPath $env:EVALUADOR_JSON -Raw -Encoding UTF8)
$excel = New-Object -ComObject Excel.Application
$libro = $null
try {
    $excel.DisplayAlerts = $false
    $excel.EnableEvents = $false
    $excel.AutomationSecurity = 3
    $libro = $excel.Workbooks.Open($archivo, 0, $false)
    if ($libro.ReadOnly) { throw "Excel abierto en solo lectura" }
    # AutoSave no debe persistir modificaciones parciales. Si existe y no se
    # puede desactivar, el bloque aborta antes de escribir.
    $auto = $null
    try { $auto = $libro.AutoSaveOn } catch { $auto = $null }
    if ($auto -eq $true) {
        $libro.AutoSaveOn = $false
        if ($libro.AutoSaveOn) { throw "No se pudo desactivar AutoSave" }
    }
    foreach ($c in $cambios) {
        $hoja = $libro.Worksheets.Item($c.hoja)
        $celda = $hoja.Cells.Item([int]$c.fila, [int]$c.columna)
        if ($celda.MergeCells -or $celda.HasFormula -or $null -ne $celda.Value2) {
            throw "Celda ocupada: $($c.id)"
        }
        for ($i=0; $i -lt 5; $i++) {
            $idcelda = $hoja.Cells.Item([int]$c.fila,($i+1))
            if ($idcelda.HasFormula -or ([string]$idcelda.Value2).Trim() -cne [string]$c.identidad_original[$i]) {
                throw "Identidad modificada: $($c.id)"
            }
        }
        if ([string]$hoja.Cells.Item(1,[int]$c.columna).Value2 -cne [string]$c.requisito) {
            throw "Encabezado modificado: $($c.id)"
        }
    }
    foreach ($c in $cambios) {
        $celda = $libro.Worksheets.Item($c.hoja).Cells.Item([int]$c.fila, [int]$c.columna)
        if ($c.tipo -eq 'precio') {
            $celda.Value2 = [double]$c.valor
            if ($celda.HasFormula -or $celda.Value2 -is [string] -or [double]$celda.Value2 -ne [double]$c.valor) {
                throw "Precio no preservado: $($c.id)"
            }
        } else {
            # El prefijo de texto evita conversión a fecha/numero/formula.
            $celda.Value2 = "'" + [string]$c.valor
            if ($celda.HasFormula -or [string]$celda.Value2 -cne [string]$c.valor) {
                throw "Texto no preservado: $($c.id)"
            }
        }
    }
    foreach ($c in $cambios) {
        $hoja = $libro.Worksheets.Item($c.hoja)
        for ($i=0; $i -lt 5; $i++) {
            $v = [string]$hoja.Cells.Item([int]$c.fila,($i+1)).Value2
            if ($v.Trim() -cne [string]$c.identidad_final[$i]) {
                throw "Identidad final inesperada: $($c.id)"
            }
        }
    }
    $libro.Save()
    Write-Output "ESCRITURA COMPLETADA"
} finally {
    if ($null -ne $libro) { $libro.Close($false) }
    $excel.Quit()
}
"""

def respaldo_verificado(ruta, hash_actual, fecha):
    respaldo = BASE / f"Respaldo_Aplicacion_{fecha}.xlsx"
    shutil.copy2(ruta,respaldo)
    if hash_archivo(respaldo)!=hash_actual or hash_archivo(ruta)!=hash_actual:
        raise ValueError("Respaldo no coincide o Excel cambió")
    return respaldo

def valores_libro(ruta):
    w=load_workbook(ruta,read_only=True,data_only=False)
    try:
        # Comparar todos los valores/formulas no vacíos de todas las hojas.
        return {s.title:{(i,j):(c.value,c.data_type) for i,row in enumerate(s.iter_rows(),1)
                         for j,c in enumerate(row,1) if c.value is not None}
                for s in w}
    finally:
        w.close()

def estructura_libro(ruta):
    # Lectura solamente: comprobar formatos visibles, combinaciones y validaciones.
    w = load_workbook(ruta, read_only=False, data_only=False)
    try:
        return {
            s.title: {
                "combinaciones": sorted(str(a) for a in s.merged_cells.ranges),
                "validaciones": str(s.data_validations),
                "formatos": {
                    c.coordinate: (c.number_format, str(c.font), str(c.fill), str(c.border),
                                   str(c.alignment), str(c.protection))
                    for row in s.iter_rows() for c in row if c.has_style and (
                        c._style.fontId or c._style.fillId or c._style.borderId or c._style.numFmtId
                        or c._style.alignmentId or c._style.protectionId)
                },
                "filas": {k:(a.height,a.hidden) for k,a in s.row_dimensions.items()},
                "columnas": {k:(a.width,a.hidden,a.min,a.max) for k,a in s.column_dimensions.items()},
            } for s in w
        }
    finally:
        w.close()

def verificar_escritura(antes, despues, cambios):
    esperado={n:dict(c) for n,c in antes.items()}
    for c in cambios:
        esperado[c["hoja"]][(c["fila"],c["columna"])]=(c["valor"],"n" if c["tipo"]=="precio" else "s")
    if esperado!=despues:
        raise ValueError("Verificación posterior fallida: revisar diferencias y respaldo; no restaurar automáticamente")

def aplicar(ruta, autorizado, confirmar_reglas=False, habilitar_produccion=False):
    r, hash_actual = validar(ruta,confirmar_reglas)
    cambios=r["cambios"]
    if not cambios:
        print("No hay cambios autorizados")
        return
    if not autorizado:
        raise ValueError("Revisa resultados e incidencias, confirma ventana exclusiva, cierre de Excel y sincronización con --confirmar.")
    if any("onedrive" in parte.casefold() for parte in ruta.parts) and not habilitar_produccion:
        raise ValueError("Producción bloqueada: primero aprueba las pruebas COM, recuperación y sincronización; luego --produccion.")
    if os.name!="nt":
        raise ValueError("La escritura COM requiere Windows y Excel de escritorio")
    fecha=datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    respaldo=respaldo_verificado(ruta,hash_actual,fecha)
    print(f"Respaldo: {respaldo.name}",flush=True)
    antes=valores_libro(respaldo)
    estructura=estructura_libro(respaldo)
    registro=BASE/f"Registro_{fecha}.json"
    guardar_json(registro,{"estado":"inicio","respaldo":respaldo.name,**r})
    try:
        with tempfile.TemporaryDirectory() as temporal:
            archivo_cambios=Path(temporal)/"cambios.json"
            guardar_json(archivo_cambios,cambios)
            entorno=os.environ.copy()
            entorno.update(EVALUADOR_EXCEL=str(ruta),EVALUADOR_HASH=hash_actual.upper(),
                           EVALUADOR_JSON=str(archivo_cambios))
            subprocess.run(["powershell","-NoProfile","-NonInteractive","-Command",COM],
                           env=entorno,check=True,timeout=180)
        verificar_escritura(antes,valores_libro(ruta),cambios)
        estructura_final = estructura_libro(ruta)

        if set(estructura) != set(estructura_final):
            raise ValueError("Se modificaron las hojas")

        for hoja in estructura:
            for categoria in estructura[hoja]:
                anterior = estructura[hoja][categoria]
                actual = estructura_final[hoja][categoria]

                if anterior != actual:
                    if categoria in ("filas", "columnas"):
                        ocultas_antes = {k for k,v in anterior.items() if v[1]}
                        ocultas_despues = {k for k,v in actual.items() if v[1]}

                        if ocultas_antes != ocultas_despues:
                            raise ValueError(f"Visibilidad modificada: {hoja}")

                        if categoria == "columnas":
                            rangos_antes = {k:v[2:] for k,v in anterior.items()}
                            rangos_despues = {k:v[2:] for k,v in actual.items()}
                            if rangos_antes != rangos_despues:
                                raise ValueError(f"Rangos modificados: {hoja}")

                        print(f"ADVERTENCIA: Dimensiones modificadas en {hoja}: {categoria}")
                    else:
                        raise ValueError(f"Estructura modificada: {hoja}/{categoria}")
    except Exception as e:
        guardar_json(registro,{"estado":"revisar_error","error":str(e),"respaldo":respaldo.name,**r})
        raise ValueError(f"Escritura no verificada; no reintentar sin revisar {registro.name} y el respaldo") from e
    guardar_json(registro,{"estado":"verificado","respaldo":respaldo.name,**r})
    print(f"Celdas actualizadas y verificadas: {len(cambios)}")
    print("Verifica sincronización OneDrive y revisión del coautor antes de reabrir.")

def main():
    parser=argparse.ArgumentParser(description="Evaluación local de ofertas; no transmite archivos")
    parser.add_argument("accion",choices=["extraer","evaluar","validar","aplicar"])
    parser.add_argument("--archivo",type=Path,default=EXCEL,
                        help="Ruta del Excel (o variable local EVALUADOR_ARCHIVO)")
    parser.add_argument("--confirmar",action="store_true",help="Autoriza escritura con Excel cerrado y ventana exclusiva")
    parser.add_argument("--confirmar-reglas",action="store_true",
                        help="Autoriza interpretaciones adicionales documentadas en regla_oficial, tras revisión humana")
    parser.add_argument("--produccion",action="store_true",help="Solo después de aprobar las pruebas de seguridad y sincronización")
    args=parser.parse_args()
    if args.archivo is None:
        parser.error("Indica --archivo o configura la variable local EVALUADOR_ARCHIVO")
    ruta=args.archivo.resolve()
    if not ruta.is_file() or ruta.suffix.lower()!=".xlsx":
        raise ValueError("Archivo Excel no encontrado")
    if args.accion=="extraer": extraer(ruta)
    elif args.accion=="evaluar": evaluar(ruta,args.confirmar_reglas)
    elif args.accion=="validar": validar(ruta,args.confirmar_reglas)
    else: aplicar(ruta,args.confirmar,args.confirmar_reglas,args.produccion)

if __name__=="__main__":
    try:
        main()
    except Exception as error:
        raise SystemExit(f"ERROR: {error}")
