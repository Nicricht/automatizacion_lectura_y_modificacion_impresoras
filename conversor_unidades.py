import math

UNIDADES = { "W": ("potencia", 1), "kW": ("potencia", 1000), "mW": ("potencia", 0.001), "mm": ("longitud", 1), 
    "cm": ("longitud", 10), "m": ("longitud", 1000), "pulgadas": ("longitud", 25.4), "B": ("informacion", 1), 
    "MB": ("informacion", 1000000), "GB": ("informacion", 1000000000), "Mb": ("informacion", 125000), "Gb": 
    ("informacion", 125000000),"MiB": ("informacion", 1024**2),
"GiB": ("informacion", 1024**3), "MHz": ("frecuencia", 1000000), "GHz": ("frecuencia", 1000000000), "meses": 
    ("garantia", 1), "años": ("garantia", 12), "dpi": ("resolucion", 1),"ppm": ("velocidad_paginas", 1),
"ipm": ("velocidad_imagenes", 1),
"hojas": ("cantidad_hojas", 1),
}


ALIAS = {
    # Longitud
    "in": "pulgadas",
    "inch": "pulgadas",
    "inches": "pulgadas",
    "pulgada": "pulgadas",

    # Potencia
    "vatio": "W",
    "vatios": "W",
    "watt": "W",
    "watts": "W",
    "w": "W",
    "kw": "kW",

    # Frecuencia
    "mhz": "MHz",
    "ghz": "GHz",

    # Tiempo
    "año": "años",
    "ano": "años",
    "mes": "meses",
    "year": "años",
    "years": "años",
    "month": "meses",
    "months": "meses",

    # Resolución
    "ppp": "dpi",
    "PPP": "dpi",
    "DPI": "dpi",

    # Velocidad
    "PPM": "ppm",
    "IPM": "ipm",
}

#Obliga al usuario a colocar unidades de medida
def resolver_unidad(unidad):   
	if not isinstance(unidad, str):        
		raise ValueError("Falta unidad o es inválida")
	unidad = unidad.strip()    
	return ALIAS.get(unidad, unidad)

# Asegurarse de que el usuario escriba un número adecuado


def validar_numero(valor):
    if type(valor) not in (int, float):
        raise ValueError("Se esperaba un número")

    try:
        finito = math.isfinite(valor)
    except OverflowError:
        raise ValueError("Número fuera del rango admitido") from None

    if not finito:
        raise ValueError("El número debe ser finito")

    if valor < 0:
        raise ValueError("El número no puede ser negativo")

    return valor



#Convertir unidades de medida en sus equivalentes
def convertir(valor, origen, destino):

	valor=validar_numero(valor)	
	origen= resolver_unidad(origen)
	destino=resolver_unidad(destino)	

	if origen not in UNIDADES:
		raise ValueError(f"Unidad desconocida: {origen}")

	if destino not in UNIDADES:
		raise ValueError(f"Unidad desconocida: {destino}")

	magnitud_o, factor_o=UNIDADES[origen]
	magnitud_d, factor_d=UNIDADES[destino]

	if magnitud_o !=magnitud_d:
		raise ValueError("Unidades incompatibles")
	resultado = valor * (factor_o / factor_d)
	return validar_numero(resultado)



