"""Motor de reglas. No abre ni modifica Excel. Python >= 3.9."""
import math
import re

# Unidades normalizadas: pulgadas, GHz, GB, dpi, mm, hojas, ppm, W, meses.
# Los booleanos son hechos documentales, NO el resultado global de una celda.
def b(*nombres):
    return {n: ("igual", True) for n in nombres}

def minimo(valor):
    return ("min", valor)

def referencia(valor):
    # "Hasta" ambiguo: igualdad acredita; valores distintos requieren criterio.
    return ("referencia", valor)

def mayor_rango(ancho_min, largo_min, ancho_max, largo_max):
    return {"ancho_min_mm": ("max", ancho_min), "largo_min_mm": ("max", largo_min),
            "ancho_max_mm": minimo(ancho_max), "largo_max_mm": minimo(largo_max)}

PANEL = b("tactil", "color", "lcd_tft")
RED = b("ethernet_10_100_1000", "wifi_b_g_n", "wifi_incluido")
FORMATOS = b("carta", "legal", "media_carta", "executive")
SOBRES = b("com10", "monarch", "dl", "c5")
IMPRESION = {"dpi_x": minimo(600), "dpi_y": minimo(600)}
ESCANEO = {"dpi_x": referencia(600), "dpi_y": referencia(600)}
ADF = {"hojas_bond_20_lb": referencia(100)}
CONSUMO = {"maximo_w": ("max", 1500)}
GARANTIA = {"meses": minimo(12)}

REGLAS = {
    "ImpresorasBN": {
        "F": b("laser", "multifuncional", "monocromatica"),
        "G": b("impresion", "copiado", "escaneo"),
        "H": {**PANEL, "wvga": ("igual", True), "pulgadas": minimo(5)},
        "I": b("dos_procesadores_compartidos"),
        "J": {"ram_gb": minimo(1)},
        "K": {**RED, **b("nfc", "wifi_direct")},
        "L": b("usb"), "M": b("bandeja_papel"),
        "N": FORMATOS,
        "O": {**FORMATOS, **SOBRES, **mayor_rango(76.2,127,215.9,355.6)},
        "P": IMPRESION, "Q": ADF, "R": b("adf_automatico", "doble_cara"),
        "S": ESCANEO, "T": b("software_red_equivalente_incluido"),
        "U": {"carta_ppm": referencia(45), "legal_ppm": referencia(36)},
        "V": CONSUMO, "W": b("energy_star"), "X": b("epeat_oro"), "Y": GARANTIA,
    },
    "Impresora Color": {
        "F": b("laser", "multifuncional", "color"),
        "G": b("impresion", "copiado", "escaneo", "envio", "almacenamiento", "fax"),
        "H": {**PANEL, "wsvga": ("igual", True), "pulgadas": minimo(10.1)},
        "I": {"doble_nucleo": ("igual", True),
              "ghz": minimo(1.8)},
        "J": {"ram_gb": minimo(3)},
        "K": {**b("disco_incluido"), "disco_gb": minimo(256)},
        "L": RED, "M": b("usb"), "N": b("bandeja_papel"),
        "O": FORMATOS, "P": mayor_rango(98,148,216,355.6),
        "Q": {**SOBRES, **mayor_rango(98,148,216,355.6)},
        "R": IMPRESION, "S": ADF, "T": b("adf_automatico", "doble_cara"),
        "U": b("software_red_equivalente_incluido"), "V": ESCANEO,
        "W": {"carta_ppm": referencia(35), "legal_ppm": referencia(70)},
        "X": CONSUMO, "Y": b("energy_star"), "Z": b("epeat_oro"), "AA": GARANTIA,
    },
}

VERSION = "2.0"
# La práctica manual del evaluador no sustituye la política oficial.
# Cada ausencia requiere fuente oficial revisada por el operador.
AUSENCIA_RECHAZA = set()

class Incidencia(ValueError):
    """No hay decisión fundada. Se informa fuera del Excel."""

def texto(v):
    return "" if v is None else str(v).strip()

def mensaje_seguro(v):
    if not isinstance(v, str) or not v.strip() or len(v) > 2048:
        raise ValueError("Se requiere texto no vacío (máximo 2048 caracteres)")
    if v.lstrip().startswith(("=", "+", "-", "@")) or any(ord(c) < 32 for c in v):
        raise ValueError("Texto potencialmente interpretable como fórmula o con controles")
    return v.strip()

def evidencia(f):
    e = f.get("evidencia")
    if not isinstance(e, dict) or any(not isinstance(e.get(k), str) or not e[k].strip() for k in
                                      ("archivo", "pagina", "fragmento", "justificacion")):
        raise ValueError("Evidencia incompleta: archivo, pagina, fragmento y justificacion")
    return e

def politica(f, confirmar_reglas):
    # Solo el operador puede activar nuevas interpretaciones con fuente oficial.
    if not confirmar_reglas:
        return False
    p = f.get("regla_oficial")
    return isinstance(p, dict) and all(isinstance(p.get(k), str) and p[k].strip() for k in
                                      ("archivo", "pagina", "fragmento", "justificacion"))

def numero(v):
    if type(v) not in (int, float) or not math.isfinite(v) or v < 0:
        raise ValueError("Se requiere un número finito no negativo")
    return v

def unidad_esperada(k):
    if k.endswith("_mm"): return "mm"
    if k.endswith("_gb"): return "GB"
    if k.startswith("dpi_"): return "dpi"
    if k.endswith("_ppm"): return "ppm"
    if k == "maximo_w": return "W"
    if k == "hojas_bond_20_lb": return "hojas"
    return {"ghz":"GHz", "meses":"meses", "pulgadas":"pulgadas"}.get(k)

def normalizar(v, u, destino):
    v = numero(v)
    if not isinstance(u, str):
        raise ValueError("Falta unidad")
    u, d = u.strip().lower(), destino.lower()
    if u == d: return v
    factores = {("ppp","dpi"):1, ("mhz","ghz"):0.001,
                ("kw","w"):1000, ("años","meses"):12, ("ano","meses"):12,
                ("año","meses"):12, ("cm","mm"):10, ("pulgadas","mm"):25.4,
                ("in","mm"):25.4, ("mm","pulgadas"):1/25.4,
                ("in","pulgadas"):1, ("ipm","ppm"):None}
    factor = factores.get((u,d))
    if factor is None:
        raise ValueError(f"Unidades incompatibles o sin equivalencia aprobada: {u}/{d}")
    return numero(v * factor)

def comparar(v, op, objetivo):
    if type(objetivo) is bool:
        if type(v) is not bool:
            raise ValueError("Se esperaba un hecho booleano")
        return "cumple" if v == objetivo else "incumple"
    numero(v)
    iguales = math.isclose(v, objetivo, rel_tol=1e-12, abs_tol=1e-9)
    if op == "referencia":
        return "cumple" if iguales else "incidencia"
    if op == "igual":
        correcto = iguales
    elif op == "min":
        correcto = v > objetivo or iguales
    elif op == "max":
        correcto = v < objetivo or iguales
    else:
        raise ValueError("Operador desconocido")
    return "cumple" if correcto else "incumple"

def evaluar_tecnico(hoja, columna, hechos, confirmar_reglas=False, observacion=""):
    reglas = REGLAS[hoja][columna]
    if not isinstance(hechos, dict) or set(hechos) != set(reglas):
        raise ValueError(f"Condiciones faltantes o ajenas: {set(hechos) ^ set(reglas)}")
    detalles = []
    for k, (op, objetivo) in reglas.items():
        f = hechos[k]
        evidencia(f)
        estado = f.get("estado")
        v = None
        if estado == "dato":
            v = f["valor"]
            if type(objetivo) is not bool:
                v = normalizar(v, f.get("unidad"), unidad_esperada(k))
            if op == "referencia" and f.get("interpretacion") in ("min", "max", "igual") and politica(f, confirmar_reglas):
                op = f["interpretacion"]
            decision = comparar(v, op, objetivo)
        elif estado == "ausente":
            decision = "no_acreditado" if ((hoja, columna, k) in AUSENCIA_RECHAZA
                                          or politica(f, confirmar_reglas)) else "incidencia"
        elif estado == "duda":
            decision = "incidencia"
        else:
            raise ValueError("Estado documental inválido: use dato, ausente o duda")
        detalles.append({**f, "criterio": k, "operador": op, "esperado": objetivo,
                         "normalizado": v, "decision": decision})
    negativas = [d for d in detalles if d["decision"] in ("incumple","no_acreditado")]
    if any(d["estado"] == "duda" for d in detalles):
        raise Incidencia("Evidencia contradictoria: revisar antes de escribir")
    if negativas:
        base = "No cumple"
    elif any(d["decision"] == "incidencia" for d in detalles):
        raise Incidencia("Condición sin resolución fundamentada: " + ", ".join(
            d["criterio"] for d in detalles if d["decision"] == "incidencia"))
    else:
        base = "Cumple"
    # Observación opcional debe ser respaldada por los hechos y revisada.
    if observacion:
        observacion = mensaje_seguro(observacion)
    elif any(d["decision"] == "no_acreditado" for d in negativas):
        observacion = "no informado: " + ", ".join(d["criterio"] for d in negativas
                                                   if d["decision"] == "no_acreditado")
    elif len(detalles) == 1 and detalles[0]["normalizado"] is not None:
        d = detalles[0]
        if type(d["normalizado"]) is not bool:
            observacion = f"{d['normalizado']:g} {unidad_esperada(d['criterio'])}"
    valor = base + (f" ({observacion})" if observacion else "")
    return valor, detalles

def evaluar_campo(tipo, f, confirmar_reglas=False):
    evidencia(f)
    estado = f.get("estado")
    if estado == "duda":
        raise Incidencia("Dato contradictorio o no determinado")
    if estado == "ausente":
        if tipo in ("plazo", "ficha") and politica(f, confirmar_reglas):
            return "No cumple (no informado)"
        raise Incidencia("Dato no acreditado; no se inventa un valor")
    if estado != "dato":
        raise ValueError("Estado documental inválido")
    v = f["valor"]
    if tipo == "precio":
        numero(v)
        # Excel utiliza números de doble precisión; evitar pérdida silenciosa.
        from decimal import Decimal
        if len(Decimal(str(v)).normalize().as_tuple().digits) > 15:
            raise ValueError("Precio supera la precisión numérica de Excel")
        return v
    if tipo == "ficha":
        if type(v) is not bool:
            raise ValueError("Ficha: valor booleano según regla documental acreditada")
        return "Cumple" if v else "No cumple"
    v = mensaje_seguro(v)
    if tipo == "rut" and not re.fullmatch(r"(?:[0-9]{1,8}|[0-9]{1,2}\.[0-9]{3}\.[0-9]{3})-[0-9Kk]", v):
        raise ValueError("RUT inválido: debe registrarse como texto con dígito verificador")
    if tipo == "plazo":
        dias = numero(f["dias_max"])
        if f.get("unidad") != "dias_corridos":
            raise Incidencia("Plazo no acreditado en días corridos; conservar su unidad y revisar bases")
        # Anexo 4: máximo 60 días corridos; literal conservado si satisface.
        if dias > 60:
            return f"No cumple ({v})"
    return v
