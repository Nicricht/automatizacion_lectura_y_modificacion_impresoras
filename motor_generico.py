
from reglas_evaluacion import normalizar, comparar, evidencia

from conversor_unidades import validar_numero, resolver_unidad, UNIDADES


def validar_requisito(requisito):
    if not isinstance(requisito, dict):
        raise ValueError("Requisito inválido")

    caracteristica = requisito.get("caracteristica")
    operador = requisito.get("operador")
    valor = requisito.get("valor")
    unidad = requisito.get("unidad")

    if not isinstance(caracteristica, str) or not caracteristica.strip():
        raise ValueError("Característica inválida")

    if operador not in ("min", "max", "igual", "referencia"):
        raise ValueError("Operador inválido")

    if type(valor) is bool:
        if operador != "igual":
            raise ValueError("Operador booleano inválido")

        if unidad is not None:
            raise ValueError("Un booleano no requiere unidad")
    else:
        validar_numero(valor)

        if resolver_unidad(unidad) not in UNIDADES:
            raise ValueError("Unidad desconocida")


def evaluar_requisito(requisito, hecho):
    validar_requisito(requisito)

    if not isinstance(hecho, dict):
        raise ValueError("Hecho inválido")

    caracteristica = requisito["caracteristica"]

    if caracteristica != hecho.get("caracteristica"):
        raise ValueError("Características diferentes")

    operador = requisito["operador"]
    objetivo = requisito["valor"]
    unidad = requisito.get("unidad")

    valor = hecho.get("valor")

    if type(objetivo) is not bool:
        valor = normalizar(valor, hecho.get("unidad"), unidad)
    elif hecho.get("unidad") is not None:
        raise ValueError("Un booleano no requiere unidad")

    return comparar(valor, operador, objetivo)

def evaluar_con_evidencia(requisito, hecho):

    validar_requisito(requisito)

    if not isinstance(hecho, dict):
        raise ValueError("Hecho inválido")

    respaldo = evidencia(hecho)

    resultado = evaluar_requisito(requisito, hecho)

    return {
        "caracteristica": requisito["caracteristica"],
        "resultado": resultado,
        "evidencia": respaldo
    }
