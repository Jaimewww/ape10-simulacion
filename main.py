"""Punto de entrada de la simulación: ``python main.py``."""

from simulacion.consola import formatear_tabla
from simulacion.ejecucion import DIRECTORIO_GRAFICOS, RUTA_CSV, ejecutar


def main():
    tabla = ejecutar()
    print(formatear_tabla(tabla))
    print()
    print(f"CSV generado: {RUTA_CSV}")
    print(f"Gráficos generados: {len(tabla)} en {DIRECTORIO_GRAFICOS}/")


if __name__ == "__main__":
    main()
