"""Investigación documental local y clasificación conservadora de evidencia.

No envía documentos institucionales a Internet. Acepta URLs públicas verificadas
por un operador; el buscador oficial puede abrirse mediante enlaces de consulta.
"""
import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote_plus, urlparse

from reglas_evaluacion import REGLAS, comparar, normalizar, unidad_esperada

ESTADOS = ("Cumple", "No cumple", "No acreditado", "Revisión manual")
CLAVES = ("dato", "ausente", "duda")
FUENTES = ("ficha_adjunta", "documentacion_proveedor", "manual_oficial",
           "fabricante", "distribuidor_autorizado", "otra")
PRIORIDAD = {fuente: indice for indice, fuente in enumerate(FUENTES)}
DIRECTORIO = Path(__file__).resolve().parent


def texto(v):
    return str(v or "").strip()


def modelo_coincide(esperado, encontrado):
    """Exige identificador completo de fabricante/modelo sin sufijos ignorados."""
    def normalizar_modelo(v):
        return re.sub(r"[^A-Z0-9]", "", texto(v).upper())
    a, b = normalizar_modelo(esperado), normalizar_modelo(encontrado)
    return bool(a and b and a == b)


def fuente_valida(e, modelo):
    if not isinstance(e, dict):
        return False, "Fuente sin estructura"
    if e.get("tipo") not in PRIORIDAD:
        return False, "Tipo de fuente desconocido"
    if not modelo_coincide(modelo, e.get("modelo")):
        return False, "Modelo exacto no coincide"
    if not texto(e.get("fragmento")) or not texto(e.get("localizacion")):
        return False, "Falta fragmento o página/localización"
    url = texto(e.get("url"))
    if url:
        partes = urlparse(url)
        if partes.scheme != "https" or not partes.hostname:
            return False, "URL HTTPS inválida"
    elif e["tipo"] not in ("ficha_adjunta", "documentacion_proveedor"):
        return False, "Fuente web sin URL"
    return True, ""


def clasificar(hoja, columna, modelo, evidencias, politica_ausencia=False):
    """Solo interpreta hechos ya acreditados: no extrae especificaciones de frases.

    Cada evidencia: criterio, estado, valor, unidad, tipo, modelo, archivo/url,
    localizacion, fragmento, opcional e incluido.
    """
    reglas = REGLAS[hoja][columna]
    detalles = []
    for criterio, (op, objetivo) in reglas.items():
        candidatas = [e for e in evidencias if e.get("criterio") == criterio]
        validas, descartadas = [], []
        for e in candidatas:
            ok, motivo = fuente_valida(e, modelo)
            if ok:
                validas.append(e)
            else:
                descartadas.append(motivo)
        validas.sort(key=lambda e: PRIORIDAD[e["tipo"]])
        fallos, cumplimientos, ambiguedades = [], [], []
        for e in validas:
            if e.get("estado") not in CLAVES:
                ambiguedades.append("Estado documental desconocido")
                continue
            if e.get("estado") == "duda":
                ambiguedades.append("La fuente declara una duda")
                continue
            if e.get("estado") == "ausente":
                continue
            if e.get("opcional") and not e.get("incluido"):
                ambiguedades.append("Característica opcional, inclusión no acreditada")
                continue
            try:
                valor = e["valor"]
                if isinstance(objetivo, bool):
                    if type(valor) is not bool:
                        raise ValueError("Hecho booleano no confirmado")
                else:
                    valor = normalizar(valor, e.get("unidad"), unidad_esperada(criterio))
                decision = comparar(valor, op, objetivo)
                if decision == "cumple":
                    cumplimientos.append(e)
                elif decision == "incumple":
                    fallos.append(e)
                else:
                    ambiguedades.append("Requisito 'hasta' necesita interpretación oficial")
            except (ValueError, KeyError, TypeError) as exc:
                ambiguedades.append(str(exc))
        if cumplimientos and fallos:
            estado = "Revisión manual"
            motivo = "Fuentes contradictorias sobre el mismo modelo"
        elif ambiguedades:
            estado = "Revisión manual" if cumplimientos or fallos or any(e.get("estado") == "duda" for e in validas) else "No acreditado"
            motivo = "; ".join(sorted(set(ambiguedades)))
        elif fallos:
            estado, motivo = "No cumple", "Incumplimiento técnico acreditado"
        elif cumplimientos:
            estado, motivo = "Cumple", "Condición acreditada"
        else:
            estado, motivo = "No acreditado", "No hay evidencia suficiente y verificable"
        detalles.append({
            "criterio": criterio, "estado": estado, "motivo": motivo,
            "fuentes": [{"tipo": e["tipo"], "url": e.get("url"),
                         "archivo": e.get("archivo"),
                         "localizacion": e["localizacion"],
                         "fragmento": e["fragmento"]} for e in validas],
            "descartes": descartadas,
        })
    estados = {d["estado"] for d in detalles}
    if "Revisión manual" in estados:
        estado = "Revisión manual"
    elif "No cumple" in estados:
        estado = "No cumple"
    elif "No acreditado" in estados:
        estado = "No acreditado"
    else:
        estado = "Cumple"
    decision = ("Cumple" if estado == "Cumple" else
                "No cumple" if estado == "No cumple" or
                (estado == "No acreditado" and politica_ausencia) else None)
    return {
        "hoja": hoja, "columna": columna, "modelo": modelo,
        "estado_evidencia": estado, "decision_excel": decision,
        "justificacion": "; ".join(f"{d['criterio']}: {d['estado']} ({d['motivo']})"
                                   for d in detalles if d["estado"] != "Cumple")
                         or "Todos los requisitos están acreditados.",
        "detalle": detalles,
    }


def consultas(marca, modelo, criterio):
    """Consultas para búsqueda web pública por modelo exacto, sin datos de proveedores."""
    frase = f'"{marca}" "{modelo}" {criterio} technical specifications'
    return [
        "https://www.google.com/search?q=" + quote_plus(frase + " site:" + dominio)
        for dominio in ("canon.com", "hp.com", "xerox.com", "ricoh.com", "brother.com")
    ]


def main():
    p = argparse.ArgumentParser(description="Clasifica evidencia revisada sin abrir ni cambiar Excel")
    p.add_argument("entrada", type=Path, help="JSON local: hoja, columna, modelo, evidencias")
    p.add_argument("--politica-ausencia", action="store_true",
                   help="Solo con aprobación documentada; permite No cumple por no acreditación")
    a = p.parse_args()
    datos = json.loads(a.entrada.read_text(encoding="utf-8"))
    casos = datos["casos"]
    if not isinstance(casos, list):
        raise ValueError("casos debe ser una lista")
    salida = [clasificar(c["hoja"], c["columna"], c["modelo"],
                         c.get("evidencias", []), a.politica_ausencia)
              for c in casos]
    documento = {"fecha_utc": datetime.now(timezone.utc).isoformat(),
                 "resultados": salida, "total": len(salida)}
    destino = DIRECTORIO / "investigacion_resultados.json"
    destino.write_text(json.dumps(documento, ensure_ascii=False, indent=2),
                       encoding="utf-8")
    print(f"Casos: {len(salida)}; informe local: {destino.name}; Excel intacto.")


if __name__ == "__main__":
    main()
