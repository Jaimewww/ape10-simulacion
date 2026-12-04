# ape10-simulacion

APE 010 · Simulación (Unidad 2): análisis y generación computacional de distribuciones de probabilidad.

Ya están disponibles los módulos de muestreo de las nueve distribuciones. La ejecución
integrada genera 10 000 muestras por distribución con semilla fija, compara las medidas
experimentales (media, varianza y desviación estándar) con las teóricas y produce nueve
gráficos. Para aceptación-rechazo, compara también la tasa experimental con la teórica.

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

La integración usará la semilla `12345`. Para Beta y Triangular, `acotadas.py`
expone `M_BETA` y `M_TRIANGULAR` para calcular la tasa teórica `1 / M`.
La tabla comparativa usará `ddof=0` para la varianza y la desviación experimentales.

## Estructura

| Archivo | Contenido |
| --- | --- |
| `acotadas.py`, `acotadas.md` | Uniforme, Beta y Triangular |
| `esperas.py`, `esperas.md` | Exponencial, Erlang y Gamma |
| `otras.py`, `otras.md` | Poisson, Johnson SU y Normal |
| `salida.py` | Tabla comparativa y exportación CSV |
| `graficas.py` | Histogramas, masas y comparación de medias |
| `main.py` | Ejecución completa de las nueve distribuciones |
| `test_*.py` | Pruebas de los módulos y de la ejecución integrada |

La ejecución integrada está disponible con `main.py`.

## Cómo ejecutar las pruebas y la simulación

```bash
python -m pip install numpy scipy pandas matplotlib
python -m unittest discover -v
python main.py
```

`main.py` genera `resultados.csv` y nueve imágenes PNG dentro de `graficos/`.

## Trabajo en equipo

Cada parte es un issue (T1 a T5) con su rama `feat/ape10-*` y su pull request, que otra
persona del equipo revisa antes de unir a `main`.
