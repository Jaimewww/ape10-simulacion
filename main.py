"""Ejecuta la simulación completa y genera la tabla y los gráficos."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from acotadas import DISTRIBUCIONES as ACOTADAS, M_BETA, M_TRIANGULAR
from esperas import DISTRIBUCIONES as ESPERAS
from graficas import graficar
from otras import DISTRIBUCIONES as OTRAS
from salida import comparar

SEMILLA = 12345
CANTIDAD = 10_000


def _catalogo():
    catalogo = {}
    catalogo.update(ACOTADAS)
    catalogo.update(ESPERAS)
    catalogo.update(OTRAS)
    return catalogo


def _envolvente(nombre):
    return {
        "Beta(2, 3)": M_BETA,
        "Triangular(0, 0.5, 1)": M_TRIANGULAR,
    }.get(nombre)


def ejecutar(ruta_csv="resultados.csv", directorio_graficos="graficos"):
    """Genera 10 000 muestras, el CSV y un gráfico por distribución."""
    rng = np.random.default_rng(SEMILLA)
    resultados = {}
    for nombre, (modelo, muestrear) in _catalogo().items():
        muestras, intentos = muestrear(rng, CANTIDAD)
        resultados[nombre] = {
            "modelo": modelo,
            "muestras": muestras,
            "intentos": intentos,
            "M": _envolvente(nombre),
        }

    tabla = comparar(resultados, ruta_csv=ruta_csv)
    directorio = Path(directorio_graficos)
    directorio.mkdir(parents=True, exist_ok=True)
    for numero, (nombre, resultado) in enumerate(resultados.items(), start=1):
        ruta = directorio / f"{numero:02d}.png"
        figura, _ = graficar(nombre, resultado["muestras"], resultado["modelo"], ruta=ruta)
        plt.close(figura)

    return tabla


def main():
    tabla = ejecutar()
    print("CSV generado: resultados.csv")
    print(f"Gráficos generados: 9 en graficos/")
    print(tabla.to_string(index=False))


if __name__ == "__main__":
    main()
