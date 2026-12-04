# Distribuciones acotadas: Uniforme, Beta y Triangular

Este modulo implementa el Issue #1 de APE 010: generar observaciones acotadas
usando exclusivamente el generador recibido y exponer modelos teoricos de SciPy.
No genera el CSV definitivo ni los graficos: corresponden a los issues #4 y #5.

## Parametros, soportes y momentos teoricos

| Nombre del catalogo | Modelo SciPy | Soporte de las muestras | Media | Varianza |
| --- | --- | --- | --- | --- |
| `Uniforme(0, 1)` | `stats.uniform(loc=0, scale=1)` | `[0, 1)` | `1/2` | `1/12` |
| `Beta(2, 3)` | `stats.beta(a=2, b=3)` | `[0, 1]` | `2/5` | `1/25` |
| `Triangular(0, 0.5, 1)` | `stats.triang(c=0.5, loc=0, scale=1)` | `[0, 1]` | `1/2` | `1/24` |

Uniforme tiene extremo inferior 0 y superior 1. Beta tiene parametros de forma
alfa=2 y beta=3, localizacion 0 y escala 1. Triangular tiene minimo 0, moda 0.5
y maximo 1; el parametro relativo de SciPy es `c=(moda-minimo)/(maximo-minimo)`.
La desviacion estandar teorica se obtiene con `modelo.std()`.

## Funciones de densidad

Todas las densidades valen cero fuera de `[0, 1]`.

- **Uniforme:** `f(x)=1` para `0 <= x <= 1`. El valor de la densidad en el
  extremo 1 no cambia las probabilidades; el muestreo directo usa `[0, 1)`.
- **Beta(2, 3):** `f(x)=12*x*(1-x)^2` para `0 <= x <= 1`, porque
  `B(2,3)=1/12`.
- **Triangular:** `f(x)=4*x` para `0 <= x <= 0.5` y `f(x)=4*(1-x)` para
  `0.5 < x <= 1`. Las dos expresiones coinciden en la moda, donde valen 2.

Para Uniforme, la media es `(a+b)/2` y la varianza `(b-a)^2/12`.
Para Beta, son `alfa/(alfa+beta)` y
`alfa*beta/((alfa+beta)^2*(alfa+beta+1))`.
Para Triangular, son `(a+m+b)/3` y
`(a^2+m^2+b^2-a*m-a*b-m*b)/18`.

## Metodos de generacion y decision sobre Beta

Se mantiene **provisionalmente el muestreo directo de NumPy para Beta**.
El Issue #1 admite metodos directos mediante `intentos=None` y exige registrar
propuestas para Triangular. Los fragmentos recuperados de la guia academica
indican aceptacion-rechazo y una eficiencia teorica del 50 %, sin asignar
explicitamente un algoritmo a cada distribucion. La interpretacion para Beta
esta pendiente de coordinacion con Jaime y Martina. No se introduce `M_BETA`
ni se modifica el contrato mientras no exista una decision expresa.

- **Uniforme:** `rng.uniform(0.0, 1.0, size=n)`; devuelve `intentos=None`.
- **Beta:** `rng.beta(2.0, 3.0, size=n)`; devuelve `intentos=None`.
- **Triangular:** aceptacion-rechazo explicita; devuelve el numero entero
  total de propuestas. No utiliza `rng.triangular()` ni `modelo.rvs()`.

Los detalles internos de NumPy para Beta no se contabilizan como propuestas
del modulo. No se declara una envolvente ni una tasa de aceptacion para los
dos metodos directos: esos datos son **no aplicables**.

## Envolvente triangular y tasa teorica

La propuesta es `X ~ Uniforme(0, 1)`, con densidad `g(x)=1` en el intervalo.
La densidad objetivo alcanza su maximo en `x=0.5`:

```text
sup f(x)/g(x) = f(0.5) = 2
M_TRIANGULAR = 2.0
f(x) <= M_TRIANGULAR * g(x) para todo x del soporte
```

En cada intento se generan una propuesta `X` y un valor independiente
`U ~ Uniforme(0, 1)` con el mismo RNG. Se acepta cuando
`U < f(X)/(M_TRIANGULAR*g(X)) = f(X)/2`.

La probabilidad teorica de aceptacion es:

```text
P(aceptar) = integral_0^1 [f(x)/(M*g(x))] * g(x) dx
           = (1/M) * integral_0^1 f(x) dx
           = 1/2 = 0.5
```

La integral de la densidad triangular es 1: cada mitad tiene area 1/2.
Se cuenta cada propuesta, aceptada o rechazada, y se termina inmediatamente
al aceptar la muestra numero `n`. No se generan lotes sobrantes. Para `n>0`,
el consumidor calcula `tasa_experimental=n/intentos`; no tiene que ser
exactamente 0.5. El numero esperado de propuestas es `2*n`.

## Contrato de integracion

Se conserva la estructura usada por `esperas.DISTRIBUCIONES`:

```python
import numpy as np
from acotadas import DISTRIBUCIONES, M_TRIANGULAR

rng = np.random.default_rng(12345)  # La semilla pertenece al consumidor.
for nombre, (modelo, muestrear) in DISTRIBUCIONES.items():
    muestras, intentos = muestrear(rng, 10_000)
    media_teorica = modelo.mean()
    varianza_teorica = modelo.var()
    if intentos is not None:
        tasa_experimental = len(muestras) / intentos
        tasa_teorica = 1.0 / M_TRIANGULAR
```

Cada estrategia recibe `muestrear(rng, n)` y devuelve una tupla
`(muestras, intentos)`. `muestras` es un arreglo NumPy de forma `(n,)`.
El consumidor proporciona un `numpy.random.Generator` y un tamano entero
no negativo. Ninguna estrategia crea un generador ni establece semillas.
Los modelos congelados ofrecen `pdf()`, `mean()`, `var()` y `std()`.

`M_TRIANGULAR` es accesible mediante `from acotadas import M_TRIANGULAR`.
Solo corresponde a Triangular; no se agrega un tercer elemento a las entradas
del catalogo. T4 puede usarlo para calcular la tasa teorica y representar los
metodos directos como "no aplica". T5 conserva la responsabilidad de integrar
el RNG con semilla 12345 y la ejecucion de las nueve distribuciones.

## Aplicaciones informaticas

- **Uniforme:** simular la posicion horizontal normalizada de clics aleatorios
  sobre un componente de interfaz, dando igual probabilidad a intervalos de
  igual longitud para una prueba de interaccion.
- **Beta:** representar la fraccion de CPU utilizada por una tarea en una
  simulacion de carga, acotada entre 0 y 1 y con media 0.4.
- **Triangular:** simular la duracion de una tarea con minimo 0 segundos,
  duracion mas probable de 0.5 segundos y maximo de 1 segundo, cuando solo
  se dispone de esas tres estimaciones para estudiar la carga de un servidor.

## Entorno y reproduccion de las pruebas

Validado en Windows con CPython **3.13.14**, NumPy **2.5.5** y SciPy **1.18.1**.
Las pruebas utilizan `unittest`, `unittest.mock`, `inspect`, `copy` y
`contextlib` de la biblioteca estandar. No se agregan dependencias de pruebas.

El entorno de esta implementacion esta fuera del repositorio, en
`$env:TEMP\ape10-issue1-20261203\venv`; no se versiona ni se modifica Python
global. Desde la raiz del repositorio, en PowerShell:

```powershell
$venv = Join-Path $env:TEMP 'ape10-issue1-20261203\venv'
# Solo si hay que recrear el entorno:
python -m venv $venv
$py = Join-Path $venv 'Scripts\python.exe'
& $py -m pip install numpy==2.5.5 scipy==1.18.1
& $py -B -m unittest test_acotadas -v
& $py -B -m unittest discover -v
& $py -m pip check
git diff --check
```

El indicador `-B` evita crear archivos bytecode en el repositorio. Se conservan
las 16 pruebas originales y se agregan 14: parametros y muestras de los metodos
directos, bloqueo de generadores internos y semillas, casos `n=0` y `n=1`,
decisiones triangulares y umbrales estrictos. El RNG se crea antes de bloquear
`np.random.default_rng`, `Generator`, `RandomState` y `seed` durante el muestreo.

Los casos triangulares controlan los siete pares `(x,u)` de la auditoria:
`(0,0)`, `(1,0)`, `(0.125,0.30)`, `(0.25,0.499)`, `(0.375,0.70)`,
`(0.625,0.80)` y `(0.875,0.20)`. **x=1 es una frontera sintetica** para
comprobar la densidad, aunque la propuesta ordinaria opera en `[0,1)`.
Se prueban tambien vecinos representables de 0, 0.5 y 1, y valores de `u`
inmediatamente menores, iguales y mayores al umbral, dentro de `[0,1)`.
La igualdad se rechaza, coherentemente con la condicion estricta `u < f(x)/2`.
Una propuesta de respaldo en la moda permite terminar tras un rechazo; las
secuencias finitas producen un fallo explicito ante solicitudes adicionales.

Para `n=0` se exige forma `(0,)`, estado del RNG intacto y `None` o cero
propuestas segun el metodo. Para `n=1` se comprueban forma `(1,)` y soporte;
la triangular verifica ademas aceptacion inmediata o rechazo y aceptacion,
sin propuestas sobrantes. No se agregan exigencias para entradas fuera del
dominio entero no negativo. Se conserva la tasa triangular exigida entre
0.48 y 0.52 con semilla 12345 y 10 000 muestras.

No se agregan pruebas estadisticas de momentos experimentales: las nuevas
comprobaciones deterministas detectan directamente las regresiones auditadas
sin tolerancias muestrales adicionales. Se mantienen los momentos teoricos
independientes y la ejecucion experimental reproducible de la seccion siguiente.

Resultado de la validacion integral: **30 pruebas de acotadas y 38 pruebas
totales correctas**, incluidas las ocho existentes de esperas. `pip check`
no encontro incompatibilidades y `git diff --check` termino con codigo 0.
Adicionalmente se revisaron los tres archivos nuevos con
`git -c core.autocrlf=false diff --no-index --check -- NUL <archivo>`, sin
diagnosticos de espacios. En ese modo Git devuelve 1 por las adiciones;
no representa un fallo de pruebas ni un error de espacios.

Resumen TDD: la implementacion original paso por RED de funcionalidad ausente
y GREEN de 4, 8 y 16 pruebas para Uniforme, Beta y Triangular; la preasignacion
del arreglo triangular mantuvo las 16 correctas. La auditoria posterior
detecto 7 de 12 mutaciones. Tras reforzar las pruebas, el codigo original
sigue en GREEN y las doce variantes defectuosas producen RED, sin modificar
`acotadas.py`. Los comandos, resultados y mutaciones quedan documentados aqui
para no depender de logs en carpetas temporales.

## Ejecucion experimental reproducible

Este fragmento imprime evidencia de validacion; no implementa la tabla CSV de
T4. Cada distribucion inicia su propio RNG con semilla 12345 para que sus
resultados no dependan del orden del catalogo. Esto es distinto del ejemplo
anterior de integracion, que comparte un RNG entre estrategias.

```powershell
@'
import numpy as np
from acotadas import DISTRIBUCIONES, M_TRIANGULAR

for nombre, (modelo, muestrear) in DISTRIBUCIONES.items():
    muestras, intentos = muestrear(np.random.default_rng(12345), 10_000)
    print(nombre)
    print("n:", len(muestras), "min:", muestras.min(), "max:", muestras.max())
    print("media experimental/teorica:", muestras.mean(), modelo.mean())
    print("varianza experimental/teorica:", muestras.var(ddof=0), modelo.var())
    print("propuestas:", intentos if intentos is not None else "no aplica")
    print("aceptacion experimental/teorica:",
          (len(muestras) / intentos, 1 / M_TRIANGULAR)
          if intentos is not None else "no aplica")
'@ | & $py -B -
```

Resultados observados con ese fragmento, usando `ddof=0` para la varianza:

| Distribucion | n | Minimo | Maximo | Media experimental | Media teorica | Varianza experimental | Varianza teorica |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Uniforme | 10000 | 0.000040221192 | 0.999728822342 | 0.495945131033 | 0.5 | 0.081983845164 | 0.083333333333 |
| Beta | 10000 | 0.003529915013 | 0.962533569446 | 0.398559634036 | 0.4 | 0.040247573973 | 0.04 |
| Triangular | 10000 | 0.008966029047 | 0.999335769499 | 0.500697562003 | 0.5 | 0.041253966765 | 0.041666666667 |

Uniforme y Beta: propuestas y tasas no aplicables. Triangular: **19944
propuestas**, tasa experimental **0.5014039310068191** y teorica **0.5**.
Dos ejecuciones independientes del fragmento produjeron exactamente la misma
salida. Estos resultados siguen siendo aplicables porque el modulo de
muestreo permanece sin cambios.

## Pruebas de mutacion

Se ejecuta cada variante en memoria y en un proceso independiente, con limite
de 15 segundos. Primero debe pasar el original. Cada variante debe ejecutar
las mismas 30 pruebas y producir fallos de comprobaciones; un problema de
importacion, infraestructura o tiempo agotado no cuenta como deteccion.
Los hashes SHA-256 de los tres archivos se comprueban despues de cada variante.

En la tabla, T=TestTriangular, U=TestUniforme y B=TestBeta; los nombres de
metodos son los de `test_acotadas.py`. Se indica un detector representativo.

| Mutacion | Auditoria anterior | Ahora | Detector |
| --- | --- | --- | --- |
| Contador +1 | Detectada | Detectada | T.test_cuenta_todas_las_propuestas_hasta_la_ultima_aceptacion |
| Contar solo aceptadas | Detectada | Detectada | T.test_cuenta_todas_las_propuestas_hasta_la_ultima_aceptacion |
| Propuesta sobrante | Detectada | Detectada | T.test_una_muestra_cuenta_rechazo_y_aceptacion_sin_sobrantes |
| Aceptacion invertida | Detectada | Detectada | T.test_casos_controlados_de_aceptacion |
| M=1.5 | Detectada | Detectada | T.test_envolvente_y_tasa_teorica |
| Beta(3,2) en el muestreador | Superviviente | Detectada | B.test_parametros_y_muestras_del_generador |
| Uniforme(0,0.9) | Superviviente | Detectada | U.test_parametros_y_muestras_del_generador |
| Modelo SciPy Beta(3,2) | Detectada | Detectada | B.test_modelo_teorico |
| Semilla interna en Beta | Detectada | Detectada | B.test_no_crea_generadores_ni_fija_semillas |
| Densidad 0.1 en extremos | Superviviente | Detectada | T.test_casos_controlados_de_aceptacion |
| Perturbacion senoidal | Superviviente | Detectada | T.test_casos_controlados_de_aceptacion |
| Denominador efectivo 2.01 | Superviviente | Detectada | T.test_umbrales_estrictos_y_vecinos |

Desde la raiz del repositorio, con `$py` definido como antes, el siguiente
comando reproduce las doce mutaciones sin escribir en los archivos originales:

```powershell
@'
import hashlib
import json
from pathlib import Path
import subprocess
import sys

files = ('acotadas.py', 'test_acotadas.py', 'acotadas.md')
def hashes():
    return {p: hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in files}

before = hashes()
source = Path('acotadas.py').read_text(encoding='utf-8')
f = 'densidad = 4.0 * x if x <= 0.5 else 4.0 * (1.0 - x)'
mutations = [
    ('contador_mas_uno', 'return muestras, intentos', 'return muestras, intentos + 1'),
    ('cuenta_solo_aceptadas', 'return muestras, intentos', 'return muestras, aceptadas'),
    ('propuesta_sobrante', 'return muestras, intentos', 'rng.uniform(0.0, 1.0)\n    rng.random()\n    return muestras, intentos'),
    ('aceptacion_invertida', 'if rng.random() < densidad / M_TRIANGULAR:', 'if rng.random() > densidad / M_TRIANGULAR:'),
    ('M_incorrecta', 'M_TRIANGULAR = 2.0', 'M_TRIANGULAR = 1.5'),
    ('beta_parametros_invertidos', 'return rng.beta(2.0, 3.0, size=n), None', 'return rng.beta(3.0, 2.0, size=n), None'),
    ('uniforme_truncada', 'return rng.uniform(0.0, 1.0, size=n), None', 'return rng.uniform(0.0, 0.9, size=n), None'),
    ('modelo_beta_incorrecto', 'stats.beta(a=2.0, b=3.0)', 'stats.beta(a=3.0, b=2.0)'),
    ('semilla_beta_interna', 'return rng.beta(2.0, 3.0, size=n), None', 'return np.random.default_rng(12345).beta(2.0, 3.0, size=n), None'),
    ('densidad_extremos_erronea', f, f + '\n        if x == 0.0 or x == 1.0:\n            densidad = 0.1'),
    ('densidad_triangular_sesgada', f, f + '\n        densidad += 0.2 * np.sin(4.0 * np.pi * x)'),
    ('denominador_2_01', 'densidad / M_TRIANGULAR:', 'densidad / (M_TRIANGULAR + 0.01):'),
]
runner = '''import io, json, sys, types, unittest
mod = types.ModuleType('acotadas')
sys.modules['acotadas'] = mod
exec(compile(sys.stdin.read(), '<mutacion-en-memoria>', 'exec'), mod.__dict__)
import test_acotadas
suite = unittest.defaultTestLoader.loadTestsFromModule(test_acotadas)
r = unittest.TextTestRunner(stream=io.StringIO(), verbosity=0).run(suite)
print(json.dumps({'tests': r.testsRun, 'failures': len(r.failures), 'errors': len(r.errors), 'detectors': sorted({t.id().split(' (')[0] for t, _ in r.failures + r.errors}), 'error_types': [tb.strip().splitlines()[-1] for _, tb in r.errors], 'detected': not r.wasSuccessful()}))
'''
def evaluate(text):
    r = subprocess.run([sys.executable, '-B', '-c', runner], input=text,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       text=True, timeout=15)
    assert r.returncode == 0, 'Infraestructura/importacion: ' + r.stdout
    return json.loads(r.stdout)

baseline = evaluate(source)
assert baseline['tests'] == 30 and not baseline['detected'], baseline
print('Original:', baseline, flush=True)
for name, old, new in mutations:
    assert source.count(old) == 1, name
    result = evaluate(source.replace(old, new))
    assert result['tests'] == baseline['tests'], result
    assert not any('_FailedTest' in t for t in result['detectors']), result
    # StopIteration procede del mock finito de la prueba original.
    # Cada mutacion debe tener ademas al menos un fallo de asercion.
    assert all(e == 'StopIteration' for e in result['error_types']), result
    assert result['detected'] and result['failures'] > 0, (name, result)
    assert hashes() == before
    print(name, json.dumps(result), flush=True)
print('12/12 detectadas; hashes de los tres archivos intactos.')
'@ | & $py -B -
```

Referencias de requisitos: [Issue #1](https://github.com/Jaimewww/ape10-simulacion/issues/1)
y contrato implementado en `esperas.py` y documentado en `esperas.md`.
