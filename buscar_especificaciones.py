"""Descubrimiento gratuito de documentación técnica pública.

Busca exclusivamente marca, modelo y requisito (nunca datos del Excel/oferta).
Los hallazgos son candidatos, NO hechos acreditados ni decisiones automáticas.
Usa Bing RSS público: puede limitar, bloquear o cambiar su respuesta.
"""
import argparse
import ipaddress
import json
import re
import socket
import ssl
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote_plus, urlparse
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET
from html import unescape
from html.parser import HTMLParser

ARCHIVO_CACHE = Path(__file__).resolve().parent / "investigacion_cache.json"
MAX_BYTES = 1_000_000
USER_AGENT = "Mozilla/5.0 (compatible; EvaluadorDocumental/1.0; public research)"


def host_permitido(url, dominio):
    p = urlparse(url)
    host = (p.hostname or "").lower().rstrip(".")
    base = dominio.lower().strip().rstrip(".")
    if not re.fullmatch(r"[a-z0-9.-]+", base):
        return False
    return p.scheme == "https" and not p.username and not p.password and (
        host == base or host.endswith("." + base))


def modelo_exacto_en_texto(modelo, contenido):
    """Exige token de modelo completo; no acepta 'ABC123X' como 'ABC123'."""
    partes = [re.escape(p) for p in re.findall(r"[A-Za-z0-9]+", modelo)]
    if not partes:
        return False
    patron = r"(?<![A-Za-z0-9])" + r"[^A-Za-z0-9]{0,3}".join(partes) + r"(?![A-Za-z0-9])"
    return bool(re.search(patron, contenido, flags=re.IGNORECASE))


class TextoHTML(HTMLParser):
    def __init__(self):
        super().__init__()
        self.texto = []
        self.oculto = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript"):
            self.oculto += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript") and self.oculto:
            self.oculto -= 1

    def handle_data(self, data):
        if not self.oculto and data.strip():
            self.texto.append(data.strip())


def descargar_texto(url, dominio, opener=urlopen):
    """Fail-closed: no seguir redirecciones fuera del dominio oficial.

    Advertencia: destinado a dominios oficiales públicos confiables, no a URLs
    arbitrarias; los controles de red institucionales deben aplicar igualmente.
    """
    if not host_permitido(url, dominio):
        raise ValueError("Dominio o HTTPS no autorizado")
    peticion = Request(url, headers={"User-Agent": USER_AGENT})
    with opener(peticion, timeout=12) as respuesta:
        destino = respuesta.geturl()
        if not host_permitido(destino, dominio):
            raise ValueError("Redirección fuera del dominio autorizado")
        tipo = respuesta.headers.get("Content-Type", "")
        if "text/html" not in tipo and "text/plain" not in tipo:
            raise ValueError("Formato no analizable automáticamente (por ejemplo PDF)")
        datos = respuesta.read(MAX_BYTES + 1)
        if len(datos) > MAX_BYTES:
            raise ValueError("Documento mayor al límite de lectura")
        html = datos.decode("utf-8", errors="replace")
        if "text/plain" in tipo:
            return html
        extractor = TextoHTML()
        extractor.feed(html)
        return " ".join(extractor.texto)


def candidatos_rss(xml, dominio):
    raiz = ET.fromstring(xml)
    encontrados = []
    for item in raiz.findall("./channel/item"):
        url = (item.findtext("link") or "").strip()
        if host_permitido(url, dominio):
            encontrados.append({"url": url,
                                "titulo": item.findtext("title") or "",
                                "resumen": unescape(re.sub("<[^>]+>", " ",
                                    item.findtext("description") or ""))})
    return encontrados


def buscar(marca, modelo, requisito, dominio, opener=urlopen):
    """Descubre enlaces y extrae contexto público; no declara Cumple."""
    if not all(isinstance(v, str) and v.strip() for v in
               (marca, modelo, requisito, dominio)):
        raise ValueError("Indica marca, modelo, requisito y dominio del fabricante")
    query = f'"{marca}" "{modelo}" {requisito} site:{dominio}'
    url = "https://www.bing.com/search?format=rss&q=" + quote_plus(query)
    with opener(Request(url, headers={"User-Agent": USER_AGENT}), timeout=12) as r:
        xml = r.read(MAX_BYTES + 1)
    if len(xml) > MAX_BYTES:
        raise ValueError("Respuesta del buscador demasiado grande")
    salida = []
    for candidato in candidatos_rss(xml, dominio)[:8]:
        try:
            pagina = descargar_texto(candidato["url"], dominio, opener)
            indice = re.search(re.escape(requisito.split()[0]), pagina, re.I)
            fragmento = pagina[max(0, indice.start()-180):indice.end()+280] if indice else ""
            valido = modelo_exacto_en_texto(modelo, pagina)
            estado = ("Candidato pendiente de comprobación" if valido else
                      "Descartado: modelo exacto no encontrado en el contenido")
            salida.append({**candidato, "estado": estado,
                           "modelo_en_documento": valido,
                           "fragmento_candidato": fragmento})
        except (ValueError, HTTPError, URLError, TimeoutError, OSError) as e:
            salida.append({**candidato, "estado": "No verificado",
                           "motivo": str(e)})
    return {"consulta_publica": query, "resultados": salida,
            "advertencia": "Ningún candidato equivale a cumplimiento demostrado."}


def main():
    p = argparse.ArgumentParser(description="Investigar especificaciones públicas sin tocar Excel")
    p.add_argument("--marca", required=True)
    p.add_argument("--modelo", required=True)
    p.add_argument("--requisito", required=True)
    p.add_argument("--dominio", required=True, help="Dominio oficial del fabricante, ej. canon.com")
    a = p.parse_args()
    try:
        informe = buscar(a.marca, a.modelo, a.requisito, a.dominio)
    except (HTTPError, URLError, TimeoutError, ET.ParseError, OSError, ValueError) as exc:
        informe = {"resultados": [], "estado": "No acreditado",
                   "motivo": "Consulta no completada: " + str(exc)}
    informe["fecha_utc"] = datetime.now(timezone.utc).isoformat()
    ARCHIVO_CACHE.write_text(json.dumps(informe, ensure_ascii=False, indent=2),
                             encoding="utf-8")
    print(json.dumps(informe, ensure_ascii=False, indent=2))
    print("Excel intacto; fuentes deben validarse antes de registrar hechos.")


if __name__ == "__main__":
    main()
