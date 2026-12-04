"""Punto de entrada de la simulación: ``python main.py``."""

from simulacion.ejecucion import DIRECTORIO_GRAFICOS, RUTA_CSV, ejecutar


def main():
    tabla = ejecutar()
    print(f"CSV generado: {RUTA_CSV}")
    print(f"Gráficos generados: {len(tabla)} en {DIRECTORIO_GRAFICOS}/")
    print(tabla.to_string(index=False))


if __name__ == "__main__":
    main()
