"""Presentación en consola de la tabla comparativa."""

from . import CANTIDAD, SEMILLA

_MEDIDAS = (
    ("Media", "Media teórica", "Media experimental"),
    ("Varianza", "Varianza teórica", "Varianza experimental"),
    ("Desv. estándar", "Desviación estándar teórica", "Desviación estándar experimental"),
)
_TASA_TEORICA = "Tasa de aceptación teórica"
_TASA_EXPERIMENTAL = "Tasa de aceptación experimental"


def _renderizar(encabezados, filas):
    """Une encabezados y filas en columnas alineadas (texto a la izquierda)."""
    anchos = [max(len(fila[i]) for fila in [encabezados, *filas]) for i in range(len(encabezados))]
    linea = lambda fila: " │ ".join(
        c.ljust(a) if i == 0 else c.center(a) for i, (c, a) in enumerate(zip(fila, anchos))
    ).rstrip()
    separador = "─┼─".join("─" * a for a in anchos)
    return "\n".join([linea(encabezados), separador, *(linea(f) for f in filas)])


def formatear_tabla(tabla):
    """Devuelve el texto de la comparación teórico/experimental y las tasas de aceptación."""
    encabezados = ["Distribución"] + [f"{nombre} (teórica / exp.)" for nombre, _, _ in _MEDIDAS]
    filas = [
        [fila["Distribución"]]
        + [f"{fila[teorica]:>8.4f} / {fila[experimental]:>8.4f}" for _, teorica, experimental in _MEDIDAS]
        for _, fila in tabla.iterrows()
    ]
    aceptacion = [
        [fila["Distribución"], f"{fila[_TASA_TEORICA]:.2%}", f"{fila[_TASA_EXPERIMENTAL]:.2%}"]
        for _, fila in tabla.iterrows()
        if fila[_TASA_TEORICA] != "no aplica"
    ]
    return "\n".join([
        f"Simulación de distribuciones · {CANTIDAD:,} muestras · semilla {SEMILLA}".replace(",", " "),
        "",
        "Medidas estadísticas",
        _renderizar(encabezados, filas),
        "",
        "Tasas de aceptación (aceptación-rechazo)",
        _renderizar(["Distribución", "Teórica", "Experimental"], aceptacion),
    ])
