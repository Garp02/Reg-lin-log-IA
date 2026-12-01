# Censo de Arrakis - diccionario de datos

2200 habitantes sintéticos - semilla 10191 - `python generar_censo_arrakis.py`

| Columna | Tipo | Descripción |
|---|---|---|
| `faccion` | categórica | Fremen, Atreides, Harkonnen, Imperial, Bene Gesserit, Cofradía, Tleilaxu |
| `subfaccion` | categórica | Ninguna; Cofradía: Agente / Navegante; Tleilaxu: Ghola / Baila Caras |
| `planeta_natal` | categórica | Arrakis, Caladan, Giedi Prime, Ix, Kaitain, Tleilax, Wallach IX |
| `ocupacion` | categórica | Militar, Comerciante, Trabajador de especia, Erudito, Servicio |
| `destiltraje` | categórica | Si / No |
| `edad` | numérica | años |
| `anios_arrakis` | numérica | años viviendo en Arrakis (nativos: igual a la edad) |
| `especia_mg_dia` | numérica | consumo diario de melange (mg) |
| `agua_l_dia` | numérica | litros de agua al día |
| `horas_sol` | numérica | horas de exposición diaria al sol |
| `melange_sangre` | **objetivo lineal** | concentración de melange en sangre (ng/mL) |
| `ojos_ibad` | **objetivo logístico** | 1 = ojos azul sobre azul |

## Variable derivada `grupo` (la que entra a los modelos)

Las subfacciones agotan su facción: `Agente + Navegante = Cofradía` y `Ghola + Baila Caras = Tleilaxu`
columna por columna. Con dummies de `faccion` y de `subfaccion` a la vez, $X$ tiene 27 columnas pero rango 25
(se viola el supuesto 4 de Gauss-Márkov, `lm` devuelve `NA`). Por eso se modela con una sola categórica:

| `grupo` | Facción | Subfacción | Habitantes | % ojos Ibad | Especia media (mg/día) |
|---|---|---|---:|---:|---:|
| Fremen (referencia) | Fremen | Ninguna | 636 | 74.5 | 8.25 |
| Atreides | Atreides | Ninguna | 318 | 4.1 | 1.72 |
| Harkonnen | Harkonnen | Ninguna | 306 | 8.8 | 3.22 |
| Imperial | Imperial | Ninguna | 211 | 6.2 | 2.12 |
| Bene Gesserit | Bene Gesserit | Ninguna | 192 | 4.2 | 3.21 |
| Cofradía-Agente | Cofradía | Agente | 137 | 30.7 | 9.48 |
| Cofradía-Navegante | Cofradía | Navegante | 116 | 81.0 | 22.22 |
| Tleilaxu-Ghola | Tleilaxu | Ghola | 145 | 8.3 | 4.55 |
| Tleilaxu-Baila Caras | Tleilaxu | Baila Caras | 139 | 13.7 | 3.07 |

31.9 % con ojos Ibad en total. Ningún grupo queda en 0 % ni en 100 %, así que no hay separación perfecta.

Categorías de referencia (iguales en Python y R): `grupo = Fremen`, `planeta_natal = Arrakis`,
`ocupacion = Comerciante`, `destiltraje = No`.

## Coeficientes verdaderos

### Lineal: `melange_sangre`

| Término | Verdadero | Estimado (R, `lm`) | Err. est. | Lectura en Dune |
|---|---:|---:|---:|---|
| Intercepto | 8.0 | 6.907 | 1.360 | |
| especia_mg_dia | 3.2 | 3.254 | 0.040 | |
| anios_arrakis | 0.45 | 0.458 | 0.022 | |
| horas_sol | 0.8 | 0.821 | 0.086 | |
| agua_l_dia | -1.5 | -1.574 | 0.174 | |
| edad | 0.05 | 0.054 | 0.014 | |
| grupo Bene Gesserit | -8.0 | -6.720 | 0.963 | metabolizan la especia |
| grupo Cofradía-Agente | +6.0 | +6.993 | 1.002 | viajan en cruceros saturados de especia |
| grupo Cofradía-Navegante | +15.0 | +16.402 | 1.177 | viven inmersos en gas de especia |
| grupo Tleilaxu-Ghola | +5.0 | +5.998 | 1.039 | crecen en tanques axolotl |
| grupo Tleilaxu-Baila Caras | -4.0 | -1.891 | 1.090 | metabolismo mutable |
| Atreides, Harkonnen, Imperial, planeta_natal, ocupacion, destiltraje | 0 | no significativos | | |

R² = 0.934 - ruido σ = 7 - 48 valores truncados en 0. Los 25 verdaderos caen en su IC 95 %.

### Logística: `ojos_ibad`

| Término | Verdadero | Estimado (R, `glm`) | Err. est. | Lectura en Dune |
|---|---:|---:|---:|---|
| Intercepto | -5.2 | -4.829 | 0.715 | |
| especia_mg_dia | 0.30 | 0.269 | 0.028 | |
| anios_arrakis | 0.12 | 0.119 | 0.013 | |
| ocupacion Trabajador de especia | 1.3 | 1.614 | 0.318 | |
| grupo Bene Gesserit | -1.2 | -1.337 | 0.532 | control del propio cuerpo |
| grupo Cofradía-Navegante | +1.0 | +1.028 | 0.520 | la especia satura también el iris |
| grupo Tleilaxu-Baila Caras | +1.5 | +1.264 | 0.514 | imitan los ojos Ibad para infiltrarse |
| resto | 0 | no significativos | | |

Exactitud 0.897 (línea base 0.681) - ROC-AUC 0.951 - AP 0.920 - Fisher scoring: 6 iteraciones.
Los 25 verdaderos caen en su IC 95 %.

## Puntos para la exposición

- **Confusión:** los Fremen tienen 74.5 % de ojos Ibad, pero su grupo no tiene efecto propio. Lo explican la especia y los años en Arrakis. Compara `glm(ojos_ibad ~ grupo)` con el modelo completo.
- **Multicolinealidad perfecta:** `faccion + subfaccion` frente a `grupo` (ver arriba).
- **Colinealidad parcial:** `grupo` y `planeta_natal` están muy asociadas; `edad` y `anios_arrakis` también (en nativos son iguales).
- **Variables sin efecto:** `planeta_natal`, `destiltraje` y casi toda `ocupacion` sirven para hablar de p-valores.
- **Odds ratio:** cada mg diario de especia multiplica los momios por e^0.30 ≈ 1.35 (estimado: 1.31).
- **Navegantes:** consumen en promedio 22 mg/día, casi 3 veces lo de un Fremen.
