
from reglas_evaluacion import normalizar, comparar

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

    caracteristica = requisito.get("caracteristica")

    if not isinstance(caracteristica, str) or not caracteristica.strip():
        raise ValueError("Característica requerida inválida")

    if caracteristica != hecho.get("caracteristica"):
        raise ValueError("Características diferentes")

    operador = requisito["operador"]
    objetivo = requisito["valor"]
    unidad = requisito["unidad"]

    valor = hecho["valor"]

    if type(objetivo) is not bool:
        valor = normalizar(valor, hecho["unidad"], unidad)

    return comparar(valor, operador, objetivo)
