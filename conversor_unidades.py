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

ALIAS = {    "in": "pulgadas",    "inch": "pulgadas",    "inches": "pulgadas",    "pulgada": "pulgadas",    "vatio": "W",    "vatios": "W",    "watt": "W",    "watts": "W",    "año": "años",    "ano": "años",    "mes": "meses",    "year": "años",    "years": "años",    "month": "meses",    "months": "meses", "ppp": "dpi",}

#Obliga al usuario a colocar unidades de medida
def resolver_unidad(unidad):   
	if not isinstance(unidad, str):        
		raise ValueError("Falta unidad o es inválida")
	unidad = unidad.strip()    
	return ALIAS.get(unidad, unidad)

# Asegurarse de que el usuario escriba un número adecuado
def validar_numero(valor):

	if valor<0:
		raise ValueError("El número no puede ser negativo")
	
	if type(valor) not in (int,float):
		raise ValueError("Se esperaba un número")
	
	if not math.isfinite(valor):
		raise ValueError("El número debe ser finito")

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
	return valor*factor_o/factor_d



