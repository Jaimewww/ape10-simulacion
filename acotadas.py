"""Estrategias de muestreo de distribuciones acotadas en [0, 1].

DISTRIBUCIONES asocia cada nombre con (modelo teorico SciPy, muestrear).
Cada muestrear(rng, n) devuelve (muestras, intentos) y usa solo el RNG recibido.
Los metodos directos devuelven intentos=None; la triangular cuenta propuestas.
La semilla se establece en el consumidor, nunca dentro de este modulo.
"""

import numpy as np
from scipy import stats


# Maximo de f(x)/g(x), con g(x)=1 para la propuesta Uniforme(0, 1).
M_TRIANGULAR = 2.0


def _muestrear_uniforme(rng, n):
    """Devuelve n muestras Uniforme(0, 1) por muestreo directo."""
    return rng.uniform(0.0, 1.0, size=n), None


def _muestrear_beta(rng, n):
    """Devuelve n muestras Beta(2, 3) por muestreo directo."""
    return rng.beta(2.0, 3.0, size=n), None


def _muestrear_triangular(rng, n):
    """Devuelve muestras triangulares y todas las propuestas hasta aceptar n.

    Se acepta X si U < f(X)/(M*g(X)), con g(X)=1 y M=2.
    El numero de propuestas incluye las aceptadas y las rechazadas.
    """
    muestras = np.empty(n, dtype=float)
    aceptadas = 0
    intentos = 0
    while aceptadas < n:
        x = rng.uniform(0.0, 1.0)
        intentos += 1
        densidad = 4.0 * x if x <= 0.5 else 4.0 * (1.0 - x)
        if rng.random() < densidad / M_TRIANGULAR:
            muestras[aceptadas] = x
            aceptadas += 1
    return muestras, intentos


DISTRIBUCIONES = {
    "Uniforme(0, 1)": (stats.uniform(loc=0.0, scale=1.0), _muestrear_uniforme),
    "Beta(2, 3)": (stats.beta(a=2.0, b=3.0), _muestrear_beta),
    "Triangular(0, 0.5, 1)": (
        stats.triang(c=0.5, loc=0.0, scale=1.0),
        _muestrear_triangular,
    ),
}
