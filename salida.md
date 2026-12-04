# Tabla comparativa de distribuciones

`salida.comparar(resultados, *, ruta_csv=None) -> pd.DataFrame` calcula estadísticas
para muestras ya generadas de distribuciones continuas o discretas. Acepta
subconjuntos del catálogo, conserva el orden de entrada y deja las muestras
intactas. Jaime Landázuri, líder del grupo, confirmó la firma de `comparar()`,
la estructura de entrada y el formato de las tasas como proporciones.

## Datos de entrada

`resultados` es un diccionario ordenado por inserción. Cada nombre de distribución
identifica un registro con estos campos.

| Campo | Contenido |
| --- | --- |
| `modelo` | Modelo teórico congelado de SciPy con `mean()`, `var()` y `std()`. |
| `muestras` | Vector unidimensional y no vacío de enteros o flotantes finitos. |
| `intentos` | `None` para muestreo directo. Para aceptación-rechazo, entero positivo que cuenta las propuestas y es al menos igual al número de muestras. |
| `M` | Constante real finita, mayor o igual a 1, obligatoria para aceptación-rechazo. En muestreo directo puede omitirse o ser `None`. |

La función lanza `KeyError` si falta `modelo`, `muestras` o `intentos`, y
`ValueError` si las muestras o los datos de aceptación incumplen el contrato.

## Cálculos y exportación

El modelo SciPy aporta la media, la varianza y la desviación estándar teóricas.
NumPy calcula la media experimental con `np.mean`, la varianza con
`np.var(muestras, ddof=0)` y la desviación estándar con `np.std(muestras, ddof=0)`.
El divisor es el tamaño de la muestra porque se describe el conjunto de valores
generados en cada ejecución, según el criterio de la práctica.

En aceptación-rechazo estándar con propuesta normalizada, la tasa teórica es
`1 / M` y la experimental es `len(muestras) / intentos`. Se expresan como
proporciones entre 0 y 1. Por ejemplo, `0.5` equivale al 50 %. En muestreo directo
ambas celdas contienen el literal `no aplica`.

Si se indica `ruta_csv`, Pandas escribe la tabla en UTF-8 con `index=False` y sin
redondeo explícito. La función siempre devuelve el `DataFrame`. El CSV tiene una
fila por distribución. Empieza con `Distribución`, seguida de los pares teórico y
experimental de media, varianza, desviación estándar y tasa de aceptación, en ese
orden.

## Ejemplo con el catálogo de esperas

```python
import numpy as np

from esperas import DISTRIBUCIONES
from salida import comparar

rng = np.random.default_rng(12345)
resultados = {}
for nombre, (modelo, muestrear) in DISTRIBUCIONES.items():
    muestras, intentos = muestrear(rng, 10_000)
    resultados[nombre] = dict(modelo=modelo, muestras=muestras, intentos=intentos)

tabla = comparar(resultados)
```

T1 y T3 aportarán las seis estrategias restantes. La validación final comprobará
el CSV con las nueve distribuciones reales, las seis medidas por fila, ambas
tasas para aceptación-rechazo y `no aplica` para muestreo directo. La ejecución
se enlazará en el Issue #4 antes de cerrarlo. Queda pendiente la integración con
T5 en `main.py` para que la tabla y las gráficas usen las mismas muestras.

## Pruebas

```bash
python -m unittest discover -v
```
