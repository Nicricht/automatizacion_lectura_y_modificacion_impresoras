"""Informe completo de pendientes: lectura de JSON, nunca escritura en Excel.

Se integra con la salida existente de evaluador_impresoras.py extraer.
"""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from investigacion_evidencia import clasificar, ESTADOS

BASE = Path(__file__).resolve().parent


def generar(pendientes, evidencias_por_id=None, politica_ausencia=False):
    evidencias_por_id = evidencias_por_id or {}
    if not isinstance(evidencias_por_id, dict):
        raise ValueError("evidencias_por_id debe ser un objeto JSON")
    resultados = []
    vistos = set()
    for p in pendientes:
        id_ = p["id"]
        if id_ in vistos:
            raise ValueError("Pendiente duplicado: " + id_)
        vistos.add(id_)
        modelo = p.get("identidad_original", [None] * 5)[4]
        tipo = p["tipo"]
        hechos = evidencias_por_id.get(id_, [])
        if tipo == "tecnico" and isinstance(modelo, str) and modelo.strip():
            r = clasificar(p["hoja"], p["celda"].rstrip("0123456789"),
                          modelo, hechos, politica_ausencia)
        else:
            motivo = ("Equipo sin modelo exacto acreditado" if tipo == "tecnico"
                      else "Campo no técnico: requiere su evidencia y regla específica")
            r = {"estado_evidencia": "No acreditado",
                 "decision_excel": None,
                 "justificacion": motivo, "detalle": []}
        resultados.append({
            "id": id_, "hoja": p["hoja"], "celda": p["celda"],
            "tipo": tipo, "requisito": p["requisito"],
            "estado_evidencia": r["estado_evidencia"],
            "decision_excel": r["decision_excel"],
            "justificacion": r["justificacion"], "detalle": r["detalle"],
        })
    desconocidos = set(evidencias_por_id).difference(vistos)
    if desconocidos:
        raise ValueError("Evidencia de celdas no pendientes: " + ", ".join(sorted(desconocidos)))
    return resultados


def main():
    p = argparse.ArgumentParser(description="Informe completo sin cambiar Excel")
    p.add_argument("--pendientes", type=Path, default=BASE / "pendientes.json")
    p.add_argument("--evidencias", type=Path,
                   help="JSON local: { \"ImpresorasBN!J2\": [evidencia, ...] }")
    p.add_argument("--politica-ausencia", action="store_true",
                   help="Solo con regla institucional aprobada")
    p.add_argument("--salida", type=Path, default=BASE / "reporte_integral.json")
    a = p.parse_args()
    datos = json.loads(a.pendientes.read_text(encoding="utf-8"))
    evidencias = json.loads(a.evidencias.read_text(encoding="utf-8")) if a.evidencias else {}
    registros = generar(datos["pendientes"], evidencias, a.politica_ausencia)
    documento = {
        "hash_extraccion": datos.get("hash_extraccion"),
        "fecha_utc": datetime.now(timezone.utc).isoformat(),
        "total_pendientes": len(registros),
        "total_con_estado": sum(r["estado_evidencia"] in ESTADOS for r in registros),
        "total_decisiones_excel": sum(r["decision_excel"] is not None for r in registros),
        "resultados": registros,
    }
    a.salida.write_text(json.dumps(documento, indent=2, ensure_ascii=False),
                        encoding="utf-8")
    print("Pendientes:", documento["total_pendientes"])
    print("Con estado y justificación:", documento["total_con_estado"])
    print("Decisiones binarias fundamentadas:", documento["total_decisiones_excel"])
    print("Informe:", a.salida, "(sin modificar Excel)")


if __name__ == "__main__":
    main()
