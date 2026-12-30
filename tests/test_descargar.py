import hashlib
import json
from datetime import date

from lupa import descargar
from lupa.config import Fuente


def test_baja_y_registra_la_fuente(tmp_path):
    origen = tmp_path / "origen.csv"
    origen.write_text("indice_tiempo,valor\n2024-01-01,1\n2024-02-01,2\n", encoding="utf-8")
    fuente = Fuente(archivo="prueba.csv", titulo="Prueba", url=origen.as_uri(),
                    pagina="https://datos.gob.ar/dataset/prueba")

    registro = descargar.descargar({"prueba": fuente}, tmp_path / "crudo", hoy=date(2026, 12, 29))

    guardado = tmp_path / "crudo" / "prueba.csv"
    assert guardado.read_bytes() == origen.read_bytes()
    datos = registro["prueba"]
    assert datos["filas"] == 2
    assert (datos["primer_periodo"], datos["ultimo_periodo"]) == ("2024-01-01", "2024-02-01")
    assert datos["sha256"] == hashlib.sha256(origen.read_bytes()).hexdigest()
    assert datos["descargado"] == "2026-12-29"
    archivo = json.loads((tmp_path / "crudo" / "fuentes.json").read_text(encoding="utf-8"))
    assert archivo == registro
