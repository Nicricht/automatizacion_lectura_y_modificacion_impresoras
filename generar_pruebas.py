from pathlib import Path
from openpyxl import Workbook

carpeta = Path("prueba_impresoras")
carpeta.mkdir(exist_ok=True)

archivo = carpeta/"requerimientos.xlsx"
print(archivo)

if not archivo.exists():
    libro=Workbook()
    hoja= libro.active()
    hoja.title="Requirements"

    #Lo que contiene la hija Requirements
    hoja.append(["Requirements", "Specification"])
    hoja.append(["RAM", ">= 1 GB"])
    hoja.append(["Display size", ">= 5 in"])
    hoja.append(["Maximum power", "<= 1500 W"])
    hoja.append(["Warranty", ">=12 months"])

    libro.save(archivo)
    print(f"Archivo creando: {archivo}")

else:
    print(f"El archivo ya existe: {archivo}")