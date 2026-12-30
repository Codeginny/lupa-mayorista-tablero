"""Baja los CSV del INDEC desde datos.gob.ar y deja constancia de cuándo y qué se bajó.

El INDEC revisa meses ya publicados, así que el repo guarda la copia exacta que se usó
y `fuentes.json` registra la fecha de descarga, el hash y el rango de cada archivo.

Uso:
    python -m lupa.descargar
"""

from __future__ import annotations

import csv
import hashlib
import json
import urllib.request
from datetime import date
from pathlib import Path

from lupa.config import FUENTES, LICENCIA, RUTA_CRUDO, Fuente

AGENTE = "lupa-mayorista-tablero (https://github.com/Codeginny)"


def bajar(url: str, destino: Path, tiempo_maximo: int = 60) -> None:
    pedido = urllib.request.Request(url, headers={"User-Agent": AGENTE})
    with urllib.request.urlopen(pedido, timeout=tiempo_maximo) as respuesta:
        contenido = respuesta.read()
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(contenido)


def describir(ruta: Path, fuente: Fuente, descargado: date) -> dict:
    with ruta.open(encoding="utf-8", newline="") as archivo:
        periodos = [fila["indice_tiempo"] for fila in csv.DictReader(archivo)]
    return {
        "titulo": fuente.titulo,
        "organismo": fuente.organismo,
        "pagina": fuente.pagina,
        "url": fuente.url,
        "licencia": LICENCIA,
        "descargado": descargado.isoformat(),
        "sha256": hashlib.sha256(ruta.read_bytes()).hexdigest(),
        "filas": len(periodos),
        "primer_periodo": min(periodos),
        "ultimo_periodo": max(periodos),
    }


def descargar(fuentes: dict[str, Fuente] = FUENTES, destino: Path = RUTA_CRUDO,
              hoy: date | None = None) -> dict[str, dict]:
    hoy = hoy or date.today()
    registro = {}
    for clave, fuente in fuentes.items():
        ruta = destino / fuente.archivo
        bajar(fuente.url, ruta)
        registro[clave] = {"archivo": fuente.archivo, **describir(ruta, fuente, hoy)}
    (destino / "fuentes.json").write_text(
        json.dumps(registro, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return registro


if __name__ == "__main__":
    for clave, datos in descargar().items():
        print(f"{clave}: {datos['filas']} filas, {datos['primer_periodo']} a "
              f"{datos['ultimo_periodo']}")
