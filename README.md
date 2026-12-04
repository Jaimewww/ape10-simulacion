# ape10-simulacion

APE 010 · Simulación (Unidad 2): análisis y generación computacional de distribuciones de probabilidad.

El programa genera 10 000 muestras de nueve distribuciones con semilla fija, compara las
medidas experimentales (media, varianza y desviación estándar) con las teóricas, y grafica
cada una con su densidad o masa teórica y las dos medias. Cuando una distribución se
muestrea por aceptación-rechazo, también registra su tasa de aceptación frente a la teórica.

## Distribuciones

| Distribución | Parámetros | Módulo |
| --- | --- | --- |
| Uniforme | [0, 1) | `acotadas.py` |
| Beta | α = 2, β = 3 | `acotadas.py` |
| Triangular | mín 0, moda 0.5, máx 1 | `acotadas.py` |
| Exponencial | escala 2 | `esperas.py` |
| Erlang | forma 3, escala 2 | `esperas.py` |
| Gamma | forma 2.5, escala 2 | `esperas.py` |
| Poisson | media 4 | `otras.py` |
| Johnson SU | a = 1, b = 2, localización 0, escala 1 | `otras.py` |
| Normal | media 0, desviación 1 | `otras.py` |

## Contrato de muestreo

Cada módulo expone `DISTRIBUCIONES`, un diccionario `nombre -> (modelo, muestrear)`:

- `modelo`: modelo teórico congelado de `scipy.stats` (de ahí salen las medidas teóricas).
- `muestrear(rng, n) -> (muestras, intentos)`: usa el generador `rng` recibido. `intentos`
  es el número de propuestas si el método es aceptación-rechazo, y `None` si el muestreo es directo.

La semilla es `12345`. La varianza y la desviación experimentales usan `ddof=0`.

## Estructura

| Archivo | Contenido |
| --- | --- |
| `acotadas.py` | Uniforme, Beta y Triangular |
| `esperas.py`, `esperas.md` | Exponencial, Erlang y Gamma |
| `otras.py`, `otras.md` | Poisson, Johnson SU y Normal |
| `salida.py`, `salida.md` | `comparar()`: tabla comparativa en CSV con Pandas |
| `graficas.py`, `main.py` | `graficar()` y ejecución completa |
| `test_*.py` | Pruebas de cada módulo |

## Uso

```bash
python -m pip install numpy scipy pandas matplotlib
python main.py                    # genera el CSV y los nueve gráficos
python -m unittest discover -v    # ejecuta las pruebas
```

## Trabajo en equipo

Cada parte es un issue (T1 a T5) con su rama `feat/ape10-*` y su pull request, que otra
persona del equipo revisa antes de unir a `main`.
