---
theme: default
title: Regresión Lineal y Logística
author: Ibrahim Munive Ramírez
info: Fundamentos históricos, matemáticos y estadísticos, con demo en Python y R sobre el censo de Arrakis.
colorSchema: dark
transition: slide-left
mdc: true
lineNumbers: false
drawings:
  persist: false
fonts:
  sans: Inter
  mono: JetBrains Mono
  weights: "400,600,700,800"
layout: cover
class: text-left
---

<div class="kicker">Ciencia de Datos - Fundamentos de IA</div>

<h1 v-motion :initial="{ y: 30, opacity: 0 }" :enter="{ y: 0, opacity: 1, transition: { delay: 150 } }">
  Regresión <span class="lin">Lineal</span><br>y <span class="log">Logística</span>
</h1>

<p class="subtitulo" v-motion :initial="{ opacity: 0 }" :enter="{ opacity: 1, transition: { delay: 450 } }">
  Quien controla la especia controla los coeficientes
</p>

<p class="muted text-sm" v-motion :initial="{ opacity: 0 }" :enter="{ opacity: 1, transition: { delay: 700 } }">
  De los mínimos cuadrados a la máxima verosimilitud.
</p>

<div class="absolute bottom-10 left-14 text-sm muted">Ibrahim Munive Ramírez</div>

<style>
.subtitulo { font-size: 1.45rem !important; font-weight: 600; color: var(--c-strong); margin-top: 0.8rem; }
</style>

<!--
00:00 (30 s). Objetivo: entender de dónde vienen ambos modelos, cómo se estiman y comprobar que tres implementaciones (propia, scikit-learn y R) dan lo mismo y recuperan los coeficientes con los que se generaron los datos. La barra inferior muestra el bloque actual.
-->

---
layout: section
---

<div class="num">01</div>

# Contexto e historia


---

# El censo de Arrakis

<FactionGrid />

<div class="grid grid-cols-[1.6fr_1fr] gap-4 mt-3 text-sm">
<div class="card">

**2 200 habitantes sintéticos** (semilla 10191), 10 variables explicativas. Dos objetivos: <span class="lin">`melange_sangre`</span> (continua, ng/mL) y <span class="log">`ojos_ibad`</span> (0/1, ojos azul sobre azul, 31.9 %). Como los datos son simulados, <span class="ok">conocemos los coeficientes verdaderos</span>.
</div>
<div class="card">

Cofradía y Tleilaxu se dividen en **subfacciones**. Para modelar se usa una sola variable `grupo` con 9 niveles (lo explicamos en la sección 02).

</div>
</div>

<!--
00:30-01:30 (1 min). Presentar las facciones: los Navegantes consumen 22 mg/día de especia (casi 3 veces lo de un Fremen). Cofradía y Tleilaxu no tienen imagen de facción: su tarjeta muestra las de sus dos subfacciones (Agente y Navegante; Ghola y Baila Caras). Los porcentajes son la proporción de ojos Ibad en cada facción.
-->

---

# ¿Qué es una regresión?

<div class="grid grid-cols-[1fr_1.3fr] gap-8 items-center">
<div>

Un modelo que aproxima la **relación de dependencia** entre variables explicativas $X$ y una variable objetivo $Y$:

<Equation>

$$
\mathbb{E}[\,Y \mid X\,] = f(X;\,\boldsymbol\beta)
$$

</Equation>

<v-clicks>

- <span class="lin">**Lineal**</span>: $Y$ continua, $f$ lineal en $\boldsymbol\beta$.
- <span class="log">**Logística**</span>: $Y \in \{0,1\}$, modela $P(Y=1 \mid X)$.

</v-clicks>

<div v-click>

<Definition term="Residuo" en="residual">

Lo que el modelo no explica de cada observación: $e_i = y_i - \hat y_i$

</Definition>

<Definition term="MCO" en="mínimos cuadrados ordinarios, OLS">

Elige los coeficientes que minimizan la suma de residuos al cuadrado: $\hat{\boldsymbol\beta} = \arg\min_{\boldsymbol\beta} \sum_i e_i^2$.

</Definition>

</div>

</div>

<div>
  <ScatterFit :fit="false" />
  <p class="text-xs muted">2 200 habitantes: melange en sangre frente a consumo diario de especia</p>
</div>

</div>

<!--
01:30-02:15 (45 s). La palabra clave es "esperanza condicional": no buscamos pasar por todos los puntos, sino describir el promedio de Y para cada valor de X. Los puntos a la derecha (más de 20 mg/día) son Navegantes de la Cofradía.
-->

---

# Dos siglos de regresión

<div class="relative mt-10">
  <div class="absolute left-0 right-0" style="top: 6px; height: 2px; background: linear-gradient(90deg, var(--c-lin), var(--c-log));" />
  <div class="grid grid-cols-6 gap-4">
    <TimelineItem v-click year="1805" title="Legendre">Publica el método de mínimos cuadrados para órbitas de cometas.</TimelineItem>
    <TimelineItem v-click year="1809" title="Gauss">Lo justifica con errores normales; afirma usarlo desde 1795.</TimelineItem>
    <TimelineItem v-click year="1838" title="Verhulst" color="log">Propone la curva logística para crecimiento poblacional.</TimelineItem>
    <TimelineItem v-click year="1886" title="Galton" color="warn">«Regresión hacia la media» en la estatura de padres e hijos.</TimelineItem>
    <TimelineItem v-click year="1944" title="Berkson" color="log">Acuña el término <em>logit</em> para ensayos biológicos.</TimelineItem>
    <TimelineItem v-click year="1958-72" title="Cox, Nelder-Wedderburn" color="ok">Regresión logística formal y los modelos lineales generalizados (se definen en la sección 02).</TimelineItem>
  </div>
</div>

<div v-click class="mt-12 card">
  <span class="warn font-bold">¿Por qué «regresión»?</span> Galton observó que los hijos de padres muy altos tienden a ser altos, pero <em>menos</em> extremos: regresan hacia la media. El nombre se quedó para todo el método.
</div>

<!--
02:15-03:00 (45 s). La disputa Legendre-Gauss por la prioridad es una buena anécdota. Galton da el nombre; Cox (1958) y los GLM (1972) unifican lineal y logística en un mismo marco.
-->

---

# Teorema de Gauss-Márkov

<div class="grid grid-cols-[1.15fr_1fr] gap-6">
<div>

Supuestos sobre $\mathbf y = X\boldsymbol\beta + \mathbf u$:

<div class="text-sm">

1. **Linealidad** en los parámetros
2. **Muestreo aleatorio** e independiente

</div>

<div v-click>

<Definition term="3. Exogeneidad">

El error no se puede predecir con $X$: $\mathbb{E}(\mathbf u \mid X) = \mathbf 0$. Se rompe al omitir una variable relevante.

</Definition>

</div>
<div v-click>

<Definition term="4. Rango completo">

Ninguna columna de $X$ es combinación lineal exacta de otras: $\operatorname{rango}(X) = p$, así $X^\top X$ es invertible.

</Definition>

</div>
<div v-click>

<Definition term="5. Homocedasticidad">

Varianza del error constante y sin correlación: $\operatorname{Var}(\mathbf u \mid X) = \sigma^2 I$.

</Definition>

</div>
</div>
<div>

<div v-click>

<Definition term="Estimador insesgado" en="unbiased" color="lin">

En promedio sobre muestras acierta: $\mathbb{E}[\hat{\boldsymbol\beta} \mid X] = \boldsymbol\beta$.

</Definition>

<Definition term="MELI" en="BLUE: best linear unbiased estimator" color="lin">

**M**ejor (menor varianza) **E**stimador **L**ineal ($\tilde{\boldsymbol\beta} = C\mathbf y$) **I**nsesgado.

</Definition>

</div>

<div v-click class="card mt-3" style="border-color: var(--c-ok)">

<span class="ok font-bold">Teorema:</span> con los supuestos 1 a 5, MCO es MELI. Lo demostramos en la sección 02.

</div>

<div v-click class="card mt-3 text-sm">

<span class="warn font-bold">Ojo:</span> la **normalidad** de $\mathbf u$ no es necesaria. Sí se usa para que las pruebas $t$ y $F$ sean exactas en muestras pequeñas.

</div>

</div>
</div>

<!--
03:00-04:00 (1 min). Qué se rompe con cada supuesto: 3 sesga (variable omitida, lo veremos con los Fremen), 4 deja XᵀX sin inversa (facción + subfacción), 5 deja MCO insesgado pero con errores estándar incorrectos.
-->

---
layout: section
---

<div class="num">02</div>

# Formulación matemática


---

# Modelo lineal en forma matricial

<div class="grid grid-cols-[1.1fr_1fr] gap-10 items-center">
<div>

<Equation>

$$
\underbrace{\mathbf{y}}_{n\times 1} = \underbrace{X}_{n\times p}\;\underbrace{\boldsymbol\beta}_{p\times 1} + \underbrace{\mathbf{u}}_{n\times 1}
$$

</Equation>

<Equation label="Suma de residuos al cuadrado">

$$
SS_{res}(\boldsymbol\beta) = \lVert \mathbf{y} - X\boldsymbol\beta \rVert^2 = \sum_{i=1}^n \big(y_i - \mathbf x_i^\top\boldsymbol\beta\big)^2
$$

</Equation>

</div>
<div v-click>

$$
X = \begin{bmatrix}
1 & x_{11} & \cdots & x_{1k}\\
1 & x_{21} & \cdots & x_{2k}\\
\vdots & \vdots & \ddots & \vdots\\
1 & x_{n1} & \cdots & x_{nk}
\end{bmatrix}
$$

<div class="muted text-sm">

La columna de unos incorpora el intercepto $\beta_0$. En el censo: $n = 2\,200$ y $p = 25$ (intercepto, 5 numéricas y 19 dummies).

</div>
</div>
</div>

<!--
04:00-04:30 (30 s). p cuenta todos los coeficientes, incluido el intercepto; k = p - 1 = 24 predictores. ¿De dónde salen 19 columnas de 4 variables categóricas? Siguiente diapositiva.
-->

---

# Variables dummy y categoría de referencia

<div class="grid grid-cols-[1.15fr_1fr] gap-6">
<div>

<Definition term="Variable dummy" en="indicadora">

Columna 0/1 que vale 1 si la observación pertenece a un nivel: $d_{ij} = \mathbb{1}[\,x_i = \text{nivel } j\,]$. Una categórica con $m$ niveles entra como $m - 1$ dummies.

</Definition>

<Definition term="Categoría de referencia">

El nivel sin columna. Su efecto queda en el intercepto y cada $\beta_j$ se lee **frente a él**.

</Definition>

<table class="compact mt-2"><tbody>
  <tr><th><code>grupo</code></th><th>Atreides</th><th>Bene G.</th><th>Cof.-Agente</th><th>Cof.-Naveg.</th><th>…</th></tr>
  <tr><td><FactionIcon grupo="Fremen" :size="16" /> <span class="ok">Fremen</span></td><td>0</td><td>0</td><td>0</td><td>0</td><td>0</td></tr>
  <tr><td><FactionIcon grupo="Atreides" :size="16" /> Atreides</td><td>1</td><td>0</td><td>0</td><td>0</td><td>0</td></tr>
  <tr><td><FactionIcon grupo="Cofradía-Navegante" :size="16" /> Navegante</td><td>0</td><td>0</td><td>0</td><td>1</td><td>0</td></tr>
</tbody></table>

</div>
<div v-click>

| Variable | Niveles | Referencia |
|---|---:|---|
| `grupo` | 9 | Fremen |
| `planeta_natal` | 7 | Arrakis |
| `ocupacion` | 5 | Comerciante |
| `destiltraje` | 2 | No |
| **Columnas** | | **8 + 6 + 4 + 1 = 19** |

<div class="text-sm mt-3">

Lectura: $\hat\beta_{\text{Navegante}} = +16.402$ ng/mL <FactionIcon grupo="Cofradía-Navegante" :size="18" /> **frente a un Fremen** <FactionIcon grupo="Fremen" :size="18" /> con igual especia, edad, agua, etc.

</div>
<div class="text-xs muted mt-2">

Python: `pd.Categorical` + `get_dummies(drop_first=True)` - R: `relevel()`

</div>
</div>
</div>

<!--
04:30-05:15 (45 s). La referencia es una decisión: cambia los coeficientes de las dummies, no las predicciones. Python y R deben usar la misma, si no las tablas no se pueden comparar. +16.402 sale de lm y de la ecuación normal del modelo completo.
-->

---

# Multicolinealidad perfecta: facción + subfacción

<div class="grid grid-cols-[1.1fr_1fr] gap-6">
<div>

<table class="compact"><tbody>
  <tr><th></th><th><code>faccion_Cofradía</code></th><th><code>sub_Agente</code></th><th><code>sub_Navegante</code></th></tr>
  <tr><td><FactionIcon grupo="Fremen" :size="16" /> Fremen</td><td>0</td><td>0</td><td>0</td></tr>
  <tr><td><FactionIcon grupo="Cofradía-Agente" :size="16" /> Cofradía-Agente</td><td>1</td><td>1</td><td>0</td></tr>
  <tr><td><FactionIcon grupo="Cofradía-Navegante" :size="16" /> Cofradía-Navegante</td><td>1</td><td>0</td><td>1</td></tr>
</tbody></table>

<v-clicks>

<div class="paso"><span class="n">1</span>

Las subfacciones **agotan** su facción, fila por fila: $\;x_{\text{Agente}} + x_{\text{Navegante}} - x_{\text{Cofradía}} = 0$

</div>
<div class="paso"><span class="n">2</span>

Existe $\mathbf c \neq \mathbf 0$ con $X\mathbf c = \mathbf 0$: $\operatorname{rango}(X) = 25 < 27$ columnas. Se rompe el **supuesto 4**.

</div>
<div class="paso"><span class="n">3</span>

$X^\top X$ es singular: si $\hat{\boldsymbol\beta}$ es solución, también lo es $\hat{\boldsymbol\beta} + t\,\mathbf c$ para todo $t$. No hay $\hat{\boldsymbol\beta}$ única.

</div>

</v-clicks>

<div v-click>

<Definition term="Multicolinealidad" en="multicollinearity">

Columnas de $X$ (casi) linealmente dependientes. **Perfecta**: $X\mathbf c = \mathbf 0$ exacto. **Imperfecta**: $X\mathbf c \approx \mathbf 0$, infla $\operatorname{Var}(\hat\beta_j)$.

</Definition>

</div>
</div>
<div v-click>

| Diseño | Columnas | Rango | cond($X^\top X$) |
|---|---:|---:|---:|
| `faccion + subfaccion` | 27 | <span class="err">25</span> | <span class="err">4e+20</span> |
| `grupo` (9 niveles) | 25 | <span class="ok">25</span> | 7.3e+05 |

<p class="text-xs muted mt-3 mb-1">R: <code>lm(... + faccion + subfaccion)</code> y <code>alias()</code></p>

```text
Coeficientes que lm no puede estimar (NA):
    subfaccionGhola subfaccionNavegante
                 NA                  NA
                    faccionCofradía  subfaccionAgente
subfaccionNavegante  1               -1
```

<div class="card text-sm mt-2" style="border-color: var(--c-ok)">

<span class="ok font-bold">Solución:</span> una sola categórica `grupo` = Fremen, …, Cofradía-Agente, Cofradía-Navegante, Tleilaxu-Ghola, Tleilaxu-Baila Caras.

</div>
</div>
</div>

<!--
05:15-06:15 (1 min). Es la "trampa de las dummies" en otra forma: aquí no es el intercepto, son dos categóricas anidadas. R no falla: elimina columnas y devuelve NA. numpy.linalg.solve sí falla o da basura (número de condición 4e20). Con grupo el modelo tiene 25 coeficientes y rango completo.
-->

---

# Minimizar la suma de residuos al cuadrado

<div class="text-sm">

Arrastra las **dos manijas** por el borde de la gráfica: la recta pasa por ambas. El mínimo de $SS_{res}$ es único y lo da MCO.

</div>
<div class="w-[66%] mx-auto">
  <ScatterFit interactive />
</div>

<p class="text-xs muted text-center" style="margin-top: 0.2rem">Vista univariada (<code>melange_sangre ~ especia_mg_dia</code>) del modelo completo de 25 coeficientes: con una sola variable se puede dibujar.</p>

<!--
06:15-07:00 (45 s). INTERACTIVO. Empezar con la recta plana en la media, subir la manija derecha, activar residuos. Pulsar "Ajuste MCO": β₀ = 10.870, β₁ = 3.965 (R² = 0.817). El indicador debe marcar "mínimo". Si las manijas quedan en el mismo borde vertical, el movimiento se ignora (pendiente infinita).
-->

---

# Gradiente de $SS_{res}$ y ecuación normal

<div class="grid grid-cols-[1.35fr_1fr] gap-6">
<div>

<v-clicks>

<div class="paso"><span class="n">1</span>

$$SS_{res}(\boldsymbol\beta) = (\mathbf y - X\boldsymbol\beta)^\top(\mathbf y - X\boldsymbol\beta) = \mathbf y^\top\mathbf y - 2\boldsymbol\beta^\top X^\top\mathbf y + \boldsymbol\beta^\top X^\top X\boldsymbol\beta$$

</div>
<div class="paso"><span class="n">2</span>

Reglas: $\nabla_{\boldsymbol\beta}(\boldsymbol\beta^\top\mathbf a) = \mathbf a$ y $\nabla_{\boldsymbol\beta}(\boldsymbol\beta^\top A\boldsymbol\beta) = 2A\boldsymbol\beta$ si $A$ es simétrica

</div>
<div class="paso"><span class="n">3</span>

$$\nabla SS_{res} = -2X^\top\mathbf y + 2X^\top X\boldsymbol\beta = -2X^\top(\mathbf y - X\boldsymbol\beta)$$

</div>
<div class="paso"><span class="n">4</span>

$$\nabla SS_{res} = \mathbf 0 \;\Longrightarrow\; X^\top X\,\hat{\boldsymbol\beta} = X^\top\mathbf y \;\Longrightarrow\; \hat{\boldsymbol\beta} = (X^\top X)^{-1}X^\top\mathbf y$$

</div>
<div class="paso"><span class="n">5</span>

$$\nabla^2 SS_{res} = 2X^\top X \succeq 0 \quad\text{pues}\quad \mathbf v^\top X^\top X\mathbf v = \lVert X\mathbf v\rVert^2 \ge 0$$

</div>

</v-clicks>

</div>
<div>

<div v-click="4">

<Definition term="Ecuación normal" color="lin">

Sistema $X^\top X\hat{\boldsymbol\beta} = X^\top\mathbf y$. Equivale a $X^\top\mathbf e = \mathbf 0$: los residuos son **ortogonales** a cada columna de $X$.

</Definition>

</div>
<div v-click="5">

<Definition term="Hessiana">

Matriz de segundas derivadas: $H_{jk} = \dfrac{\partial^2 J}{\partial\beta_j\,\partial\beta_k}$. Describe la curvatura de la pérdida.

</Definition>

<Definition term="Convexidad">

$J$ es convexa si $H \succeq 0$ en todo punto. Entonces todo punto crítico es **mínimo global**.

</Definition>

</div>

<div v-click class="card text-sm mt-2">

Caso $p = 2$: $\hat\beta_1 = \dfrac{\sum (x_i - \bar x)(y_i - \bar y)}{\sum (x_i - \bar x)^2}$, $\hat\beta_0 = \bar y - \hat\beta_1\bar x$. En el censo: **10.870** y **3.965** por sumatorias, ecuación normal y sklearn.

</div>
</div>
</div>

<!--
07:00-08:15 (1 min 15 s). Un clic por paso. Si se usa J = SS_res / 2n (como en el código), el mínimo es el mismo: solo cambia la escala. El paso 5 es el que garantiza que no hay mínimos locales.
-->

---

# Insesgadez y varianza de $\hat{\boldsymbol\beta}$

<div class="grid grid-cols-[1.4fr_1fr] gap-6">
<div>

<v-clicks>

<div class="paso"><span class="n">1</span>

Sustituir $\mathbf y = X\boldsymbol\beta + \mathbf u$: $\;\hat{\boldsymbol\beta} = (X^\top X)^{-1}X^\top(X\boldsymbol\beta + \mathbf u) = \boldsymbol\beta + (X^\top X)^{-1}X^\top\mathbf u$

</div>
<div class="paso"><span class="n">2</span>

$$\mathbb{E}[\hat{\boldsymbol\beta} \mid X] = \boldsymbol\beta + (X^\top X)^{-1}X^\top\,\underbrace{\mathbb{E}[\mathbf u \mid X]}_{=\,\mathbf 0\ \text{(exogeneidad)}} = \boldsymbol\beta$$

</div>
<div class="paso"><span class="n">3</span>

$$\operatorname{Var}(\hat{\boldsymbol\beta} \mid X) = (X^\top X)^{-1}X^\top\,\underbrace{\operatorname{Var}(\mathbf u \mid X)}_{=\,\sigma^2 I\ \text{(homocedasticidad)}}\,X(X^\top X)^{-1}$$

</div>
<div class="paso"><span class="n">4</span>

$$\operatorname{Var}(\hat{\boldsymbol\beta} \mid X) = \sigma^2(X^\top X)^{-1}X^\top X(X^\top X)^{-1} = \sigma^2(X^\top X)^{-1}$$

</div>

</v-clicks>

</div>
<div v-click>

<Equation label="Error estándar" color="ok">

$$
\operatorname{EE}(\hat\beta_j) = \hat\sigma\sqrt{\big[(X^\top X)^{-1}\big]_{jj}}, \qquad \hat\sigma^2 = \frac{SS_{res}}{n - p}
$$

</Equation>

| En el censo | $\hat\beta_j$ | EE |
|---|---:|---:|
| especia (varía mucho) | 3.254 | 0.040 |
| <FactionIcon grupo="Cofradía-Navegante" :size="16" /> Navegante (116 obs.) | 16.402 | 1.177 |
| <FactionIcon grupo="Bene Gesserit" :size="16" /> Bene Gesserit (192 obs.) | −6.720 | 0.963 |

<div class="text-sm">

$\hat\sigma = 6.938$ (verdadero: 7). Grupos pequeños, poca información: errores estándar grandes.

</div>

</div>
</div>

<!--
08:15-09:30 (1 min 15 s). El paso 2 usa solo exogeneidad; el 4 usa homocedasticidad. Rango completo se usó para que exista la inversa. Ninguno usa normalidad.
-->

---

# Gauss-Márkov: idea de la prueba

<div class="grid grid-cols-[1.4fr_1fr] gap-6">
<div>

<v-clicks>

<div class="paso"><span class="n">1</span>

Otro estimador lineal: $\;\tilde{\boldsymbol\beta} = C\mathbf y$, con $C = (X^\top X)^{-1}X^\top + D$

</div>
<div class="paso"><span class="n">2</span>

Insesgado para todo $\boldsymbol\beta$: $\;\mathbb{E}[\tilde{\boldsymbol\beta} \mid X] = \boldsymbol\beta + DX\boldsymbol\beta = \boldsymbol\beta \;\Longrightarrow\; DX = 0$

</div>
<div class="paso"><span class="n">3</span>

$$\operatorname{Var}(\tilde{\boldsymbol\beta} \mid X) = \sigma^2 CC^\top = \sigma^2(X^\top X)^{-1} + \sigma^2 DD^\top$$

<div class="text-xs muted">

Los términos cruzados $\sigma^2 DX(X^\top X)^{-1}$ se anulan porque $DX = 0$.

</div>

</div>
<div class="paso"><span class="n">4</span>

$$\operatorname{Var}(\tilde{\boldsymbol\beta} \mid X) - \operatorname{Var}(\hat{\boldsymbol\beta} \mid X) = \sigma^2 DD^\top \succeq 0$$

</div>

</v-clicks>

</div>
<div v-click>

<div class="card" style="border-color: var(--c-ok)">

<span class="ok font-bold">Conclusión:</span> ningún estimador lineal insesgado tiene menor varianza que MCO, coeficiente por coeficiente: $\operatorname{Var}(\tilde\beta_j) \ge \operatorname{Var}(\hat\beta_j)$. MCO es **MELI**.

</div>

<div class="card mt-4 text-sm">

| Supuesto | Dónde se usa |
|---|---|
| 3. Exogeneidad | insesgadez |
| 4. Rango completo | existe $(X^\top X)^{-1}$ |
| 5. Homocedasticidad | $\sigma^2 CC^\top$ |
| Normalidad | **no se usa** |

</div>
</div>
</div>

<!--
09:30-10:15 (45 s). Solo la idea: cualquier otro estimador lineal insesgado es MCO más "ruido" D, y ese ruido solo puede sumar varianza. Si hay heterocedasticidad, MCO sigue insesgado pero deja de ser el de menor varianza (lo sería MCO ponderado).
-->

---

# Descomposición de la varianza y $R^2$

<div class="grid grid-cols-[1.35fr_1fr] gap-6">
<div>

<v-clicks>

<div class="paso"><span class="n">1</span>

$$y_i - \bar y = (\hat y_i - \bar y) + (y_i - \hat y_i) = (\hat y_i - \bar y) + e_i$$

</div>
<div class="paso"><span class="n">2</span>

$$\underbrace{\sum (y_i - \bar y)^2}_{SS_{tot}} = \underbrace{\sum (\hat y_i - \bar y)^2}_{SS_{reg}} + \underbrace{\sum e_i^2}_{SS_{res}} + 2\sum (\hat y_i - \bar y)\,e_i$$

</div>
<div class="paso"><span class="n">3</span>

Por la ecuación normal $X^\top\mathbf e = \mathbf 0$: la columna de unos da $\sum e_i = 0$ y $\hat{\mathbf y}^\top\mathbf e = \hat{\boldsymbol\beta}^\top X^\top\mathbf e = 0$. El término cruzado es **0**.

</div>
<div class="paso"><span class="n">4</span>

$$SS_{tot} = SS_{reg} + SS_{res} \quad\Longrightarrow\quad R^2 = \frac{SS_{reg}}{SS_{tot}} = 1 - \frac{SS_{res}}{SS_{tot}}$$

</div>

</v-clicks>

</div>
<div>

<div v-click="4">

<Definition term="R²" en="coeficiente de determinación" color="lin">

Proporción de la variación de $Y$ que explica el modelo: $R^2 = 1 - SS_{res}/SS_{tot} \in [0, 1]$ (con intercepto).

</Definition>

<Definition term="R² ajustado" color="lin">

Penaliza por número de predictores $k$: $\;R^2_{adj} = 1 - (1 - R^2)\dfrac{n-1}{n-k-1}$. Solo sube si la variable aporta.

</Definition>

</div>

<div v-click class="card mt-2 text-sm">

<div class="ss"><div class="reg" style="width: 93.43%">SS<sub>reg</sub> 1 489 530</div><div class="res" /></div>

$SS_{tot} = 1\,594\,217$, $SS_{res} = 104\,687$

$R^2 = 0.9343$ - $R^2_{adj} = 0.9336$ ($n = 2\,200$, $k = 24$)

</div>
</div>
</div>

<style>
.ss { display: flex; height: 1.4rem; border-radius: 4px; overflow: hidden; margin-bottom: 0.4rem; font-size: 0.7rem; }
.ss .reg { background: var(--c-lin); color: var(--c-bg); font-weight: 700; padding-left: 0.4rem; display: flex; align-items: center; }
.ss .res { flex: 1; background: var(--c-err); }
</style>

<!--
10:15-11:15 (1 min). La descomposición solo vale con intercepto (por eso Σe_i = 0). La barra muestra 93.4 % explicado (ocre) y 6.6 % residual (rojo). Salidas de demo_python.py, sección LINEAL MÚLTIPLE.
-->

---

# ¿Por qué no usar MCO con $Y \in \{0, 1\}$?

<div class="grid grid-cols-[1.5fr_1fr] gap-8 items-center">

<SigmoidPlay linear :sigmoid="false" />

<div>

### Modelo de probabilidad lineal

<v-clicks>

- Predice <span class="warn">**fuera de [0, 1]**</span> (zonas sombreadas).
- $\operatorname{Var}(Y\mid X) = p(1-p)$: viola la **homocedasticidad** por construcción.
- El efecto marginal es constante, aunque una probabilidad cerca de 0 o 1 debería cambiar poco.

</v-clicks>

<p class="text-xs muted mt-4">Vista univariada: <code>ojos_ibad ~ especia_mg_dia</code>. Azul: con ojos Ibad.</p>

</div>
</div>

<!--
11:15-11:45 (30 s). Aquí rompemos el supuesto 5 de forma inevitable. La recta supera 1 para consumos altos de especia (la nota bajo la gráfica lo calcula con los datos). Necesitamos una función que lleve ℝ a (0, 1).
-->

---

# Sigmoide, momios y logit

<div class="grid grid-cols-[1fr_1.1fr] gap-8 items-center">
<div>

<Equation label="Sigmoide" color="log">

$$
p = \sigma(z) = \frac{1}{1 + e^{-z}}, \qquad z = \mathbf x^\top\boldsymbol\beta
$$

</Equation>

<div v-click>

<Definition term="Momios" en="odds" color="log">

$\text{odds} = \dfrac{p}{1-p} \in (0, \infty)$. Si $p = 0.75$, los momios son 3 a 1.

</Definition>

<Definition term="Log-odds" color="log">

El logaritmo de los momios: $\ln\dfrac{p}{1-p} \in \mathbb{R}$. Vale 0 cuando $p = 0.5$.

</Definition>

<Definition term="Logit" color="log">

La función $\operatorname{logit}(p) = \ln\frac{p}{1-p}$, inversa de la sigmoide: $\operatorname{logit}(\sigma(z)) = z$.

</Definition>

</div>

<div v-click class="text-sm">

El modelo es **lineal en los log-odds**, no en la probabilidad: $\operatorname{logit}(p) = \mathbf x^\top\boldsymbol\beta$.

</div>

</div>

<div>
  <SigmoidPlay />
  <p class="text-xs muted">Vista univariada: <code>ojos_ibad ~ especia_mg_dia</code></p>
</div>

</div>

<!--
11:45-12:30 (45 s). La línea punteada vertical es la frontera de decisión: z = 0, p = 0.5, especia = −β₀/β₁ = 7.938 mg/día (salida de demo_python.py).
-->

---

# La logística como GLM

<div class="grid grid-cols-2 gap-8">
<div>

<Definition term="GLM" en="modelo lineal generalizado" color="log">

$g\big(\mathbb{E}[Y \mid X]\big) = X\boldsymbol\beta$, con $Y$ de la familia exponencial. La lineal es el caso $g(\mu) = \mu$ con $Y$ normal.

</Definition>

<Definition term="Función de enlace" en="link" color="log">

La $g$ que conecta la media con el predictor lineal. En la logística: $g(p) = \operatorname{logit}(p)$, el enlace **canónico** de la binomial.

</Definition>

<Definition term="Familia binomial" color="log">

$Y \mid X \sim \text{Bernoulli}(p)$: $\;P(Y = y) = p^y(1-p)^{1-y}$, $\;\operatorname{Var}(Y\mid X) = p(1-p)$.

</Definition>

<p class="text-xs muted">En R: <code>glm(y ~ ., family = binomial(link = 'logit'))</code></p>

</div>
<div>

### Derivada de la sigmoide

<v-clicks>

<div class="paso p-log"><span class="n">1</span>

$$\sigma(z) = (1 + e^{-z})^{-1} \;\Longrightarrow\; \sigma'(z) = \frac{e^{-z}}{(1 + e^{-z})^2}$$

</div>
<div class="paso p-log"><span class="n">2</span>

$$\sigma'(z) = \frac{1}{1 + e^{-z}} \cdot \frac{e^{-z}}{1 + e^{-z}}$$

</div>
<div class="paso p-log"><span class="n">3</span>

$$\frac{e^{-z}}{1 + e^{-z}} = 1 - \frac{1}{1 + e^{-z}} = 1 - \sigma(z)$$

</div>
<div class="paso p-log"><span class="n">4</span>

$$\boxed{\sigma'(z) = \sigma(z)\big(1 - \sigma(z)\big)} \quad\text{máximo } \tfrac14 \text{ en } z = 0$$

</div>

</v-clicks>

<div v-click class="text-sm">

Por eso el efecto marginal de $x_j$ sobre $p$ es $\beta_j\,p(1-p) \le \beta_j/4$.

</div>

</div>
</div>

<!--
12:30-13:30 (1 min). Con el enlace canónico, Newton y Fisher scoring coinciden (lo usaremos en IRLS). La derivada σ(1 − σ) es la que aparece en el gradiente y en la hessiana de la log-loss.
-->

---

# Máxima verosimilitud

<div class="grid grid-cols-[1.25fr_1fr] gap-8">
<div>

<v-clicks>

<div class="paso p-log"><span class="n">1</span>

Una observación: $\;P(y_i \mid \mathbf x_i) = p_i^{\,y_i}(1-p_i)^{1-y_i}$, con $p_i = \sigma(\mathbf x_i^\top\boldsymbol\beta)$

</div>
<div class="paso p-log"><span class="n">2</span>

$$L(\boldsymbol\beta) = \prod_{i=1}^n p_i^{\,y_i}(1-p_i)^{1-y_i} \quad\text{(independencia)}$$

</div>
<div class="paso p-log"><span class="n">3</span>

$$\ell(\boldsymbol\beta) = \ln L = \sum_{i=1}^n \big[y_i \ln p_i + (1-y_i)\ln(1-p_i)\big]$$

</div>
<div class="paso p-log"><span class="n">4</span>

$$J(\boldsymbol\beta) = -\tfrac{1}{n}\,\ell(\boldsymbol\beta) \quad\Longrightarrow\quad \max \ell \;\Longleftrightarrow\; \min J$$

</div>

</v-clicks>

</div>
<div>

<Definition term="Verosimilitud" en="likelihood" color="log">

Probabilidad de los datos observados vista como función de los parámetros: $L(\boldsymbol\beta) = P(\mathbf y \mid X; \boldsymbol\beta)$.

</Definition>

<Definition term="MLE" en="estimador de máxima verosimilitud" color="log">

$\hat{\boldsymbol\beta} = \arg\max_{\boldsymbol\beta} L(\boldsymbol\beta)$: los parámetros que hacen más probables los datos.

</Definition>

<Definition term="Log-loss / entropía cruzada" color="log">

$J = -\frac1n\sum\big[y_i\ln p_i + (1-y_i)\ln(1-p_i)\big]$. Castiga mucho las predicciones seguras y equivocadas.

</Definition>

</div>
</div>

<!--
13:30-14:15 (45 s). Tres nombres para lo mismo: minimizar log-loss, maximizar verosimilitud, MLE. En la lineal con errores normales, MLE coincide con MCO.
-->

---

# Gradiente, hessiana y convexidad de la log-loss

<div class="grid grid-cols-[1.45fr_1fr] gap-6">
<div>

<v-clicks>

<div class="paso p-log"><span class="n">1</span>

Regla de la cadena con $\sigma' = \sigma(1-\sigma)$: $\;\dfrac{\partial p_i}{\partial\boldsymbol\beta} = p_i(1-p_i)\,\mathbf x_i$

</div>
<div class="paso p-log"><span class="n">2</span>

$$\frac{\partial}{\partial\boldsymbol\beta}\big[y_i\ln p_i + (1-y_i)\ln(1-p_i)\big] = \Big[\frac{y_i}{p_i} - \frac{1-y_i}{1-p_i}\Big]p_i(1-p_i)\,\mathbf x_i = (y_i - p_i)\,\mathbf x_i$$

</div>
<div class="paso p-log"><span class="n">3</span>

$$\nabla J = \tfrac{1}{n}\sum_i (p_i - y_i)\,\mathbf x_i = \tfrac{1}{n}\,X^\top(\mathbf p - \mathbf y)$$

</div>
<div class="paso p-log"><span class="n">4</span>

$$H = \nabla^2 J = \tfrac{1}{n}\sum_i p_i(1-p_i)\,\mathbf x_i\mathbf x_i^\top = \tfrac{1}{n}X^\top W X, \quad W = \operatorname{diag}\big(p_i(1-p_i)\big)$$

</div>
<div class="paso p-log"><span class="n">5</span>

$$\mathbf v^\top H\mathbf v = \tfrac{1}{n}\sum_i \underbrace{p_i(1-p_i)}_{>\,0}\big(\mathbf x_i^\top\mathbf v\big)^2 \ge 0 \;\Longrightarrow\; J \text{ convexa}$$

</div>

</v-clicks>

</div>
<div>

<div v-click="3" class="card text-sm">

<span class="lin font-bold">Misma forma que MCO:</span> $\nabla SS_{res} \propto X^\top(X\boldsymbol\beta - \mathbf y)$. Solo cambia $X\boldsymbol\beta$ por $\sigma(X\boldsymbol\beta)$.

</div>

<div v-click="5" class="card text-sm mt-3" style="border-color: var(--c-ok)">

<span class="ok font-bold">Convexa:</span> todo mínimo local es global; descenso de gradiente y Newton llegan al mismo $\hat{\boldsymbol\beta}$.

</div>

<div v-click class="card text-sm mt-3" style="border-color: var(--c-warn)">

<span class="warn font-bold">Sin forma cerrada:</span> $X^\top\big(\sigma(X\boldsymbol\beta) - \mathbf y\big) = \mathbf 0$ no es lineal en $\boldsymbol\beta$. Hay que iterar.

</div>

<p v-click class="text-xs muted mt-3">Con MSE en lugar de log-loss, la pérdida con sigmoide no es convexa.</p>

</div>
</div>

<!--
14:15-15:30 (1 min 15 s). El paso 2 es la simplificación clave: los p_i(1 − p_i) se cancelan. El paso 5 dice que H es semidefinida positiva; es definida positiva si X tiene rango completo y 0 < p_i < 1 (por eso evitamos separación perfecta en los datos).
-->

---

# Newton e IRLS

<div class="grid grid-cols-[1.4fr_1fr] gap-6">
<div>

<v-clicks>

<div class="paso p-log"><span class="n">1</span>

Taylor de segundo orden: $\;J(\boldsymbol\beta + \boldsymbol\delta) \approx J(\boldsymbol\beta) + \nabla J^\top\boldsymbol\delta + \tfrac12\boldsymbol\delta^\top H\boldsymbol\delta$

</div>
<div class="paso p-log"><span class="n">2</span>

Minimizar en $\boldsymbol\delta$: $\;H\boldsymbol\delta = -\nabla J \;\Longrightarrow\; \boldsymbol\beta^{(t+1)} = \boldsymbol\beta^{(t)} - H^{-1}\nabla J$

</div>
<div class="paso p-log"><span class="n">3</span>

Sustituir $\nabla J$ y $H$:

$$\boldsymbol\beta^{(t+1)} = (X^\top W X)^{-1}X^\top W\mathbf z, \qquad \mathbf z = X\boldsymbol\beta^{(t)} + W^{-1}(\mathbf y - \mathbf p)$$

</div>
<div class="paso p-log"><span class="n">4</span>

Cada paso es una **ecuación normal ponderada**: MCO de $\mathbf z$ sobre $X$ con pesos $p_i(1-p_i)$ que se recalculan.

</div>

</v-clicks>

</div>
<div>

<div v-click="4">

<Definition term="IRLS / Fisher scoring" color="log">

Mínimos cuadrados reponderados iterativamente. Fisher scoring usa la información esperada $\mathbb{E}[H]$; con enlace canónico coincide con Newton. Es lo que hace `glm`.

</Definition>

</div>
<div v-click>

<Definition term="Regularización L2" en="ridge" color="warn">

Penaliza coeficientes grandes: $J_\lambda = J + \frac{\lambda}{2}\lVert\boldsymbol\beta\rVert^2$, hessiana $H + \lambda I$. sklearn minimiza $\frac12\lVert\boldsymbol\beta\rVert^2 + C\sum_i \ell_i$: `C=np.inf` la quita.

</Definition>

</div>
</div>
</div>

<!--
15:30-16:45 (1 min 15 s). Newton usa curvatura: converge cuadráticamente cerca del óptimo (el número de cifras correctas se duplica en cada paso). El costo es resolver un sistema p × p por iteración. L2 se menciona aquí porque sklearn la aplica por defecto en la demo.
-->

---

# Encontrar el MLE

<p>Ajusta a mano o deja que el gradiente lo encuentre - vista univariada <code>ojos_ibad ~ especia_mg_dia</code></p>

<div class="grid grid-cols-2 gap-8">
<div>

### A mano

<SigmoidPlay interactive />

</div>
<div>

### Descenso de gradiente en vivo

<GradientDescent />

<div class="text-sm muted mt-3">

Con $x$ estandarizada, como en `reg_log.py`. Modelo completo (25 coeficientes): nuestro GD con $\eta = 1$ necesita <span class="warn">3 728</span> pasos; IRLS, <span class="log">6</span>.

</div>

</div>
</div>

<!--
16:45-18:00 (1 min 15 s). INTERACTIVO. Ejecutar con η = 1 (309 pasos), luego 0.2 (1 573) y 0.05 (6 314): mismo mínimo, distinto costo. Los tres llegan a β₀ = −2.7697, β₁ = 0.3489.
-->

---

# Convergencia: descenso de gradiente frente a IRLS

<div class="grid grid-cols-2 gap-6">
<div>

<ConvergencePlot metrica="loss" />

</div>
<div>

<ConvergencePlot metrica="grad" />

</div>
</div>

<div class="grid grid-cols-[1.4fr_1fr] gap-6 mt-2 items-center">

<div class="compact">

| Método | Costo por paso | Pasos (censo) | Requiere |
|---|---|---:|---|
| <span class="lin">Ecuación normal (lineal)</span> | $O(np^2 + p^3)$, una vez | 1 | $X^\top X$ invertible |
| <span class="warn">Descenso de gradiente</span> | $O(np)$ | 3 728 | $\eta$, escala, tolerancia |
| <span class="log">Newton / IRLS</span> | $O(np^2 + p^3)$ | 6 | hessiana invertible |

</div>

<div class="text-sm">

Salidas reales de `reg_log.py` (modelo completo, $x$ estandarizada). Nunca invertimos $X^\top X$: resolvemos el sistema con <span class="lin">`np.linalg.solve`</span> / <span class="lin">`solve()`</span>.

</div>
</div>

<!--
18:00-19:00 (1 min). Izquierda: log-loss menos su mínimo, en escala log. GD baja de forma lineal (en escala log) y lenta; IRLS cae en picada: convergencia cuadrática. Derecha: la norma del gradiente; GD se detiene al cruzar la tolerancia 1e-7. Cerrar el bloque 2 aquí (19:00).
-->

---
layout: section
---

<div class="num">03</div>

# Propiedades y aplicaciones


---

# Interpretación: regresión lineal

<Equation>

$$
\widehat{\text{melange}} = 6.907 + \mathbf{3.254}\,\text{especia} + 0.458\,\text{años} - 1.574\,\text{agua} + 16.402\,\text{Navegante} + \cdots
$$

</Equation>

<div class="text-sm">

$\beta_j$: cambio esperado en $Y$ ante un aumento unitario en $X_j$, <strong>manteniendo constantes</strong> las demás variables. Por grupo (ng/mL frente a un Fremen comparable):

</div>

<div v-click class="mt-2"><GroupCoefs modelo="lin" /></div>

<div class="grid grid-cols-4 gap-4 mt-4">
  <MetricCard v-click value="+3.254" label="ng/mL por mg de especia" sub="IC 95 %: [3.176, 3.332]" />
  <MetricCard v-click value="0.934" label="R²" sub="univariado: 0.817" color="ok" />
  <MetricCard v-click value="0.9336" label="R² ajustado" sub="penaliza por k = 24" color="ok" />
  <MetricCard v-click value="6.90" label="RMSE" sub="ng/mL - ruido simulado σ = 7" color="warn" />
</div>

<!--
19:00-20:15 (1 min 15 s). La pendiente univariada era 3.965; controlando por las demás baja a 3.254, muy cerca del verdadero 3.2. La especia sola absorbía parte del efecto de los años en Arrakis y del grupo. Navegantes +16.4 (verdadero +15): viven en gas de especia. RMSE 6.90 ≈ σ = 7: lo que queda es ruido.
-->

---

# ¿Por qué $e^{\beta_j}$ es un odds ratio?

<div class="grid grid-cols-[1.35fr_1fr] gap-6">
<div>

<v-clicks>

<div class="paso p-log"><span class="n">1</span>

$$\ln \text{odds}(\mathbf x) = \beta_0 + \beta_1 x_1 + \cdots + \beta_j x_j + \cdots + \beta_k x_k$$

</div>
<div class="paso p-log"><span class="n">2</span>

Subir $x_j$ en 1 con lo demás fijo ($\mathbf x + \mathbf e_j$): todo se cancela salvo $\beta_j$

$$\ln \text{odds}(\mathbf x + \mathbf e_j) - \ln \text{odds}(\mathbf x) = \beta_j$$

</div>
<div class="paso p-log"><span class="n">3</span>

$$\frac{\text{odds}(\mathbf x + \mathbf e_j)}{\text{odds}(\mathbf x)} = e^{\beta_j} \quad\text{no depende de } \mathbf x$$

</div>
<div class="paso p-log"><span class="n">4</span>

Dummy: $e^{\beta_{\text{Baila Caras}}} = \dfrac{\text{odds de un Baila Caras}}{\text{odds de un Fremen comparable}}$. IC: $e^{\hat\beta_j \pm 1.96\,\operatorname{EE}}$

</div>

</v-clicks>

</div>
<div>

<div v-click="3">

<Definition term="Odds ratio" en="razón de momios" color="log">

Cociente de momios entre dos perfiles: $\text{OR} = e^{\beta_j}$. OR > 1 aumenta los momios; OR < 1 los reduce; OR = 1, sin efecto.

</Definition>

</div>

<div v-click class="card text-sm mt-3">

| Término | $\hat\beta_j$ | OR | IC 95 % |
|---|---:|---:|---|
| especia (por mg) | 0.269 | 1.31 | [1.24, 1.38] |
| <FactionIcon grupo="Tleilaxu-Baila Caras" :size="16" /> Baila Caras | 1.264 | 3.54 | [1.29, 9.69] |
| <FactionIcon grupo="Bene Gesserit" :size="16" /> Bene Gesserit | −1.337 | 0.26 | [0.09, 0.74] |

</div>

<p v-click class="text-xs muted mt-2">Cuidado: OR multiplica momios, no probabilidades.</p>

</div>
</div>

<!--
20:15-21:15 (1 min). La constancia del OR es la gran ventaja interpretativa del logit: el efecto en probabilidad sí depende de x (efecto marginal β p(1 − p)), pero el OR no. Baila Caras: verdadero e^1.5 = 4.48; estimado 3.54.
-->

---

# Interpretación: regresión logística

<Equation color="log">

$$
\ln\frac{p}{1-p} = -4.829 + \mathbf{0.269}\,\text{especia} + 0.119\,\text{años} + 1.614\,\text{Trab. especia} - 1.337\,\text{BG} + \cdots
$$

</Equation>

<div v-click class="text-sm mb-1">

Odds ratio de cada grupo frente a Fremen, $e^{\hat\beta}$:

</div>
<div v-after><GroupCoefs modelo="log" /></div>

<div class="grid grid-cols-[1fr_1fr_1.3fr] gap-4 mt-3 items-center">
  <MetricCard v-click value="× 1.31" label="por mg de especia" sub="OR = e^β - IC 95 %: [1.24, 1.38]" color="log" />
  <MetricCard v-click value="× 5.02" label="Trabajador de especia" sub="frente a Comerciante - IC: [2.69, 9.37]" color="log" />
<div v-click>

| especia (mg/día) | $p$ | Momios |
|---:|---:|---:|
| 2 | 0.112 | 0.126 |
| 5 | 0.264 | 0.359 |
| 10 | 0.672 | 2.053 |
| 15 | 0.922 | 11.752 |

</div>
</div>

<div v-click class="text-sm mt-2">

Vista univariada ($\hat\beta_1 = 0.3489$): los momios se multiplican por 1.418 por mg, pero la probabilidad **no** crece a ritmo constante. Efecto marginal máximo: $\beta_1/4 = 0.087$ por mg.

</div>

<!--
21:15-22:30 (1 min 15 s). Error común: decir "aumenta 0.269 la probabilidad". β está en escala log-odds. Los odds ratios e IC salen de exp(cbind(coef, confint.default)) en reg_log.R. Con chips: Baila Caras × 3.54 (imitan los ojos Ibad), Navegante × 2.79, Bene Gesserit × 0.26 (controlan su cuerpo).
-->

---

# Variable de confusión: ¿los Fremen tienen ojos Ibad?

<div class="grid grid-cols-[1fr_1.1fr] gap-6">
<div>

<table class="compact"><tbody>
  <tr><th>Grupo</th><th>n</th><th>% Ibad</th><th>especia</th><th>años Arrakis</th></tr>
  <tr><td><FactionIcon grupo="Cofradía-Navegante" :size="16" label /></td><td>116</td><td><b>81.0</b></td><td>22.22</td><td>7.2</td></tr>
  <tr><td><FactionIcon grupo="Fremen" :size="16" label /></td><td>636</td><td><b>74.5</b></td><td>8.25</td><td>36.2</td></tr>
  <tr><td><FactionIcon grupo="Cofradía-Agente" :size="16" label /></td><td>137</td><td>30.7</td><td>9.48</td><td>7.1</td></tr>
  <tr><td><FactionIcon grupo="Tleilaxu-Baila Caras" :size="16" label /></td><td>139</td><td>13.7</td><td>3.07</td><td>5.9</td></tr>
  <tr><td><FactionIcon grupo="Harkonnen" :size="16" label /></td><td>306</td><td>8.8</td><td>3.22</td><td>7.2</td></tr>
  <tr><td><FactionIcon grupo="Tleilaxu-Ghola" :size="16" label /></td><td>145</td><td>8.3</td><td>4.55</td><td>7.3</td></tr>
  <tr><td><FactionIcon grupo="Imperial" :size="16" label /></td><td>211</td><td>6.2</td><td>2.12</td><td>7.0</td></tr>
  <tr><td><FactionIcon grupo="Bene Gesserit" :size="16" label /></td><td>192</td><td>4.2</td><td>3.21</td><td>8.3</td></tr>
  <tr><td><FactionIcon grupo="Atreides" :size="16" label /></td><td>318</td><td>4.1</td><td>1.72</td><td>6.3</td></tr>
</tbody></table>

<div v-click class="mt-2">

<Definition term="Variable de confusión" en="confounder">

Variable que influye en $X$ y en $Y$. Si se omite, su efecto se atribuye a $X$: el coeficiente queda **sesgado** (falla la exogeneidad).

</Definition>

</div>
</div>
<div v-click>

Coeficientes logit frente a Fremen:

<table class="compact"><tbody>
  <tr><th></th><th>Solo grupo</th><th>p</th><th>Completo</th><th>p</th><th>Verdadero</th></tr>
  <tr><td><FactionIcon grupo="Atreides" :size="16" /> Atreides</td><td>−4.229</td><td>7e−46</td><td>−0.006</td><td class="ok">0.99</td><td>0</td></tr>
  <tr><td><FactionIcon grupo="Harkonnen" :size="16" /> Harkonnen</td><td>−3.409</td><td>1e−53</td><td>−0.150</td><td class="ok">0.73</td><td>0</td></tr>
  <tr><td><FactionIcon grupo="Imperial" :size="16" /> Imperial</td><td>−3.797</td><td>1e−36</td><td>0.276</td><td class="ok">0.56</td><td>0</td></tr>
  <tr><td><FactionIcon grupo="Cofradía-Agente" :size="16" /> Agente</td><td>−1.890</td><td>5e−20</td><td>0.549</td><td class="ok">0.22</td><td>0</td></tr>
  <tr><td><FactionIcon grupo="Tleilaxu-Ghola" :size="16" /> Ghola</td><td>−3.479</td><td>2e−28</td><td>−0.216</td><td class="ok">0.68</td><td>0</td></tr>
  <tr><td><FactionIcon grupo="Bene Gesserit" :size="16" /> Bene G.</td><td>−4.209</td><td>1e−29</td><td>−1.337</td><td class="warn">0.012</td><td>−1.2</td></tr>
  <tr><td><FactionIcon grupo="Tleilaxu-Baila Caras" :size="16" /> Baila Caras</td><td>−2.917</td><td>2e−28</td><td>1.264</td><td class="warn">0.014</td><td>1.5</td></tr>
  <tr><td><FactionIcon grupo="Cofradía-Navegante" :size="16" /> Navegante</td><td>0.379</td><td>0.14</td><td>1.028</td><td class="warn">0.048</td><td>1.0</td></tr>
</tbody></table>

<div v-click class="card mt-3 text-sm" style="border-color: var(--c-warn)">
Ser Fremen <strong>no</strong> causa los ojos Ibad: los Fremen consumen más especia y llevan más años en Arrakis. Al controlar ambas, desaparecen los efectos de grupo falsos y quedan los tres verdaderos.
</div>
</div>
</div>

<!--
22:30-24:00 (1 min 30 s). Es el supuesto 3 de Gauss-Márkov en acción. Baila Caras cambia de signo: parecía tener menos ojos Ibad que un Fremen (−2.9), pero frente a un Fremen con su misma especia y años tiene más (+1.26). Tablas de reg_log.R (glm) y demo_python.py.
-->

---

# Evaluación sin umbral fijo: curvas ROC y PR

<div class="grid grid-cols-[1fr_1fr_0.95fr] gap-5 items-start">
<div>

<ROCCurve />

</div>
<div>

<PRCurve />

</div>
<div>

<Definition term="Precisión" en="precision" color="log">

De los que el modelo marca como Ibad, cuántos lo son: $\dfrac{VP}{VP + FP}$.

</Definition>

<Definition term="Recall" en="sensibilidad, TPR" color="log">

De los que tienen ojos Ibad, cuántos detecta: $\dfrac{VP}{VP + FN}$.

</Definition>

<Definition term="ROC-AUC" color="log">

Área bajo la curva TPR frente a FPR. Es $P(\hat p_{+} > \hat p_{-})$: la probabilidad de ordenar bien un par positivo-negativo. Azar: 0.5.

</Definition>

<div class="text-xs muted">

AP (precisión promedio): área bajo la curva PR, $\sum_k (R_k - R_{k-1})P_k$. Su azar es la prevalencia.

</div>

</div>
</div>

<div class="mt-1"><UmbralSlider /></div>

<!--
24:00-25:30 (1 min 30 s). INTERACTIVO. Mover el umbral: el punto dorado recorre ambas curvas. Umbral bajo, mucho recall y poca precisión; umbral alto, lo contrario. AUC = 0.951 y AP = 0.920 (el azar daría 0.5 y 0.319). Probabilidades del modelo completo exportadas por exportar_slidev.py.
-->

---

# Desbalance de clases: 32 % frente a 68 %

<ConfusionMatrix />

<div class="mt-3"><UmbralSlider :resumen="false" /></div>

<div class="grid grid-cols-2 gap-4 mt-3 text-sm">
<div v-click class="card">

Un modelo que diga siempre «sin ojos Ibad» acierta el **68.09 %** sin aprender nada: es la <span class="warn">línea base</span> de la clase mayoritaria. La exactitud hay que compararla con ella.

</div>
<div v-click class="card">

Con umbral 0.5: exactitud 0.897, precisión 0.857, recall 0.813. El recall es menor: el modelo falla más en la clase minoritaria. Bajar el umbral gana recall a costa de precisión.

</div>
</div>

<!--
25:30-27:00 (1 min 30 s). INTERACTIVO: la matriz usa el mismo umbral que las curvas de la diapositiva anterior. Con 0.5: VN 1 403, FP 95, FN 131, VP 571 (igual en Python propia, sklearn C=∞ y R). Verde: aciertos; rojo: errores; la intensidad es el porcentaje de la fila. Métricas en la muestra de ajuste; con datos reales habría que medirlas en un conjunto de prueba.
-->

---

# Aplicaciones reales

<div class="grid grid-cols-2 gap-6 mt-4">
<div class="card" style="border-top: 3px solid var(--c-lin)">

### <span class="lin">Lineal</span>

<v-clicks>

- **Elasticidad precio-demanda**: modelo log-log, $\beta$ es la elasticidad.
- **Proyección de ventas** con tendencia y estacionalidad.
- **Costos operativos** en función del volumen producido.

</v-clicks>

</div>
<div class="card" style="border-top: 3px solid var(--c-log)">

### <span class="log">Logística</span>

<v-clicks>

- **Credit scoring**: probabilidad de impago, interpretable y auditable.
- **Churn**: qué clientes tienen mayor riesgo de abandono.
- **Diagnóstico clínico**: riesgo de enfermedad según factores.

</v-clicks>

</div>
</div>

<p v-click class="mt-6 text-center muted">Su ventaja frente a modelos más complejos: coeficientes <strong>interpretables</strong> y <strong>pruebas de hipótesis</strong>.</p>

<!--
27:00-28:00 (1 min). Cerrar bloque 3 en 28:00.
-->

---
layout: section
---

<div class="num">04</div>

# Demostración en vivo

<p class="muted">Python propia, scikit-learn y R</p>

---

# Mismo dato, tres caminos

```mermaid {scale: 0.85}
flowchart LR
  D[(censo_arrakis.csv<br/>n = 2200)] --> P[Python<br/>implementación propia]
  D --> S[Python<br/>scikit-learn]
  D --> R[R<br/>propia, lm, glm]
  P --> C{¿Mismos β̂?<br/>¿Cerca de los verdaderos?}
  S --> C
  R --> C
  style D fill:#2A1D12,stroke:#8DB580,color:#F0D2A8
  style P fill:#2A1D12,stroke:#D9A066,color:#F0D2A8
  style S fill:#2A1D12,stroke:#D9A066,color:#F0D2A8
  style R fill:#2A1D12,stroke:#5B9AF7,color:#F0D2A8
  style C fill:#2A1D12,stroke:#E2B84F,color:#F0D2A8
```

<div class="grid grid-cols-3 gap-3 mt-4 text-sm">
  <div v-click class="card"><span class="ok font-bold">Controlar:</span> mismo dato, misma variable <code>grupo</code>, mismas categorías de referencia, mismo intercepto.</div>
  <div v-click class="card"><span class="warn font-bold">Regularización:</span> sklearn aplica L2 por defecto en la logística.</div>
  <div v-click class="card"><span class="log font-bold">Convergencia:</span> GD con tolerancia frente a Newton frente a IRLS.</div>
</div>

<!--
28:00-29:00 (1 min). Abrir VS Code. Plan: Python propia (5 min), sklearn (3 min 30 s), R (5 min 30 s), comparación final (2 min).
-->

---

# Python - regresión lineal propia

````md magic-move {lines: true}
```python
class RegresionLinealSimple:

    def fit(self, x: list[float], y: list[float]) -> None:

        suma_x = sum(x)
        suma_y = sum(y)
        # Sigma x_i y_i
        suma_xy = sum(xi * yi for xi, yi in zip(x, y))
        suma_x2 = sum(xi ** 2 for xi in x)

        # b_1 = (n Sigma x_i y_i - Sigma x_i Sigma y_i) / (n Sigma x_i^2 - (Sigma x_i)^2)
        self.b1 = (len(x) * suma_xy - suma_x * suma_y) / (len(x) * suma_x2 - suma_x ** 2)
        # b_0 = (Sigma y_i - b_1 Sigma x_i) / n
        self.b0 = (suma_y - self.b1 * suma_x) / len(x)
```

```python
class RegresionLinealMultiple:

    def _matriz_diseno(self, X: np.ndarray) -> np.ndarray:

        unos = np.ones((X.shape[0], 1))

        return np.hstack((unos, X))

    def fit(self, X: np.ndarray | pd.DataFrame, y: np.ndarray) -> None:

        # Ecuación normal X^T X b = X^T y, sin invertir X^T X
        X_aumentada = self._matriz_diseno(X)
        self.b = np.linalg.solve(X_aumentada.T @ X_aumentada, X_aumentada.T @ y)
```

```python
REFERENCIAS = {'grupo': 'Fremen', 'planeta_natal': 'Arrakis',
               'ocupacion': 'Comerciante', 'destiltraje': 'No'}

def agregar_grupo(df: pd.DataFrame) -> pd.DataFrame:
    # faccion y subfaccion juntas son colineales: se combinan en una sola categórica
    df = df.copy()
    df['grupo'] = df['faccion'].where(df['subfaccion'] == 'Ninguna',
                                      df['faccion'] + '-' + df['subfaccion'])
    return df.drop(columns = ['faccion', 'subfaccion'])

def codificar(df: pd.DataFrame, referencias: dict[str, str] = REFERENCIAS) -> pd.DataFrame:
    for columna, referencia in referencias.items():
        # La referencia va primero para que drop_first la elimine
        otras = sorted(c for c in df[columna].unique() if c != referencia)
        df[columna] = pd.Categorical(df[columna], categories = [referencia] + otras)
    return pd.get_dummies(df, columns = list(referencias), drop_first = True, dtype = float)
```
````

<!--
Archivo: demo/python/reg_lin.py. Sumatorias (simple), ecuación normal (múltiple), grupo y one-hot con referencia fija.
29:00-31:30 (2 min 30 s). Avanzar con clic entre las tres versiones. La segunda omite las líneas de conversión a arreglo. Remarcar que np.linalg.solve resuelve el sistema sin calcular la inversa y que agregar_grupo evita la multicolinealidad perfecta.
-->

---

# Python - regresión logística propia

````md magic-move {lines: true}
```python {*|1-4|6-15|17-19}
        # Estandarizar: escalas parecidas permiten una sola tasa de aprendizaje
        media = X.mean(axis = 0)
        desviacion = X.std(axis = 0)
        Z_aumentada = self._matriz_diseno((X - media) / desviacion)

        g = np.zeros(Z_aumentada.shape[1])
        self.n_iter = 0
        while True:
            p = self.sigmoide(Z_aumentada @ g)
            # Gradiente de la log-loss: Z^T (sigma(Zg) - y) / n
            gradiente = Z_aumentada.T @ (p - y) / len(y)
            if np.linalg.norm(gradiente) < self.tol or self.n_iter == self.max_iter:
                break
            g = self._paso(Z_aumentada, y, g, p, gradiente)
            self.n_iter += 1

        # Regresar a la escala original: b_j = g_j / s_j,  b_0 = g_0 - Sigma g_j m_j / s_j
        b_pendientes = g[1:] / desviacion
        self.b = np.concatenate(([g[0] - np.sum(b_pendientes * media)], b_pendientes))
```

```python
class RegresionLogistica(RegresionLinealMultiple):

    def _paso(self, Z, y, g, p, gradiente):

        # Descenso de gradiente: g <- g - lr * gradiente
        return g - self.lr * gradiente


class RegresionLogisticaIRLS(RegresionLogistica):

    def _paso(self, Z, y, g, p, gradiente):

        # Newton: H = Z^T W Z / n con W = diag(p (1 - p)); g <- g - H^{-1} gradiente
        w = p * (1 - p)
        hessiana = (Z * w[:, None]).T @ Z / len(y)

        return g - np.linalg.solve(hessiana, gradiente)
```
````

<!--
Archivo: demo/python/reg_log.py. RegresionLogistica hereda la matriz de diseño y el predictor lineal; predict_proba le aplica la sigmoide. IRLS solo cambia el paso. Sin regularización.
31:30-34:00 (2 min 30 s). Fragmento de fit() (se omite el registro del historial). Puntos: (1) estandarizar dentro de fit, (2) gradiente y paro por norma < tol = 1e-7, contando pasos, (3) volver a la escala original para comparar con sklearn y R. Segundo clic: IRLS es la misma clase con otro _paso.
-->

---

# Python - scikit-learn

<div class="grid grid-cols-[1.45fr_1fr] gap-5">
<div>

```python {all|1|3-4|6-9}
sk_lin = LinearRegression().fit(X, y_lin)

sk_sin = LogisticRegression(C = np.inf, solver = 'newton-cholesky').fit(X, y_log)
sk_l2 = LogisticRegression(solver = 'newton-cholesky').fit(X, y_log)

# lbfgs (solver por defecto) con variables sin escalar
with warnings.catch_warnings(record = True) as avisos:
    warnings.simplefilter('always', ConvergenceWarning)
    sk_lbfgs = LogisticRegression(C = np.inf).fit(X, y_log)
```

</div>
<div class="flex flex-col gap-3 text-sm">
  <div v-click class="card">

<span class="lin font-bold">LinearRegression</span> usa mínimos cuadrados vía SVD (LAPACK `gelsd`): no invierte $X^\top X$.

</div>
  <div v-click class="card"><span class="warn font-bold">LogisticRegression</span> penaliza con L2 y <code>C=1</code> por defecto; <code>C=np.inf</code> la elimina.</div>
  <div v-click class="card"><span class="log font-bold">lbfgs sin escalar</span> no converge en sus 100 iteraciones por defecto: queda a <span class="warn">1.04</span> del óptimo. <code>newton-cholesky</code> converge en 6.</div>
</div>
</div>

<!--
34:00-36:30 (2 min 30 s). Ejecutar: cd demo/python && python demo_python.py. El caso lbfgs es la misma lección que nuestro GD: con escalas distintas, los métodos de primer orden sufren. Las advertencias de lbfgs se capturan en el script y se reportan en una tabla.
-->

---

# Resultados en Python

<div class="grid grid-cols-[1fr_1.35fr] gap-6">
<div>

### <span class="lin">Lineal</span> (modelo completo)

| | Propia | sklearn |
|---|---:|---:|
| Intercepto | 6.9074 | 6.9074 |
| especia | 3.2540 | 3.2540 |
| anios_arrakis | 0.4582 | 0.4582 |
| <FactionIcon grupo="Cofradía-Navegante" :size="16" /> Navegante | 16.4019 | 16.4019 |
| $R^2$ | 0.9343 | 0.9343 |
| ms | 0.20 | 2.20 |

<div class="text-sm muted">

Univariada: sumatorias 1.55 ms, ecuación normal 0.03 ms, sklearn 0.35 ms; los tres dan 10.869999 / 3.965405.

</div>
</div>
<div>

### <span class="log">Logística</span>

| | GD | IRLS | sklearn C=∞ | sklearn L2 |
|---|---:|---:|---:|---:|
| Intercepto | −4.8286 | −4.8286 | −4.8286 | <span class="warn">−4.6952</span> |
| especia | 0.2692 | 0.2692 | 0.2692 | <span class="warn">0.2745</span> |
| Trab. especia | 1.6141 | 1.6141 | 1.6141 | <span class="warn">1.4281</span> |
| <FactionIcon grupo="Bene Gesserit" :size="16" /> Bene G. | −1.3372 | −1.3372 | −1.3372 | <span class="warn">−1.1464</span> |
| Pasos | 3 728 | 6 | 6 | 5 |
| ms | 358.09 | 3.02 | 4.68 | 4.81 |

<div class="text-sm muted">

AUC: 0.9513 (propia y C=∞), 0.9512 (L2). La L2 encoge sobre todo las dummies.

</div>
</div>
</div>

<!--
36:30-37:30 (1 min). Respaldo por si falla la demo (demo/python/salida_python.txt). Los tiempos dependen de la máquina; lo importante es el orden de magnitud. sklearn lineal es más lento que la propia por la validación de entradas, no por el álgebra. Nuestra IRLS es tan rápida como sklearn.
-->

---

# R - implementación propia y validación

<CodeComparison left="reg_lin.R" right="reg_log.R">
<template #left>

```r
leer_censo <- function(ruta = 'datos/censo_arrakis.csv') {
  censo <- read.csv(ruta, encoding = 'UTF-8')
  grupo <- ifelse(censo$subfaccion == 'Ninguna', censo$faccion,
                  paste(censo$faccion, censo$subfaccion, sep = '-'))
  censo$grupo <- relevel(factor(grupo), ref = 'Fremen')
  # ... planeta_natal, ocupacion y destiltraje igual
}
reg_lin_matricial <- function(X, y) {
  # Ecuación normal X^T X b = X^T y, sin invertir X^T X
  b <- solve(t(X) %*% X, t(X) %*% y)
  setNames(as.vector(b), colnames(X))
}
lineal <- lm(formula_lin, data = censo)
```

</template>
<template #right>

```r
  repeat {
    p <- sigmoide(Z %*% g)
    gradiente <- t(Z) %*% (p - y) / length(y)
    if (sqrt(sum(gradiente^2)) < tol || n_iter == max_iter) break
    g <- g - lr * gradiente
    n_iter <- n_iter + 1
  }

logistica <- glm(formula_log, data = censo,
                 family = binomial(link = 'logit'))
odds <- exp(cbind(OR = coef(logistica), confint.default(logistica)))
```

</template>
</CodeComparison>

<style>
.slidev-code { font-size: 0.64rem !important; }
</style>

<!--
37:30-40:30 (3 min). Ejecutar desde la raíz: Rscript demo/r/reg_lin.R y Rscript demo/r/reg_log.R. reg_lin.R empieza mostrando la multicolinealidad perfecta con faccion + subfaccion (NA y alias). El GD de R también da 3 728 pasos. Propia frente a lm: 3.2e−12; frente a glm: 4.2e−05.
-->

---

# R - lectura de la salida

<div class="grid grid-cols-2 gap-6">
<div>

### <span class="lin">lm</span>

<table class="compact"><tbody>
  <tr><th></th><th>Estimación</th><th>Err. est.</th><th>t</th><th>p</th></tr>
  <tr><td>especia</td><td>3.2540</td><td>0.0398</td><td>81.80</td><td>&lt; 2e-16</td></tr>
  <tr><td>anios_arrakis</td><td>0.4582</td><td>0.0223</td><td>20.58</td><td>&lt; 2e-16</td></tr>
  <tr><td>agua_l_dia</td><td>−1.5735</td><td>0.1737</td><td>−9.06</td><td>&lt; 2e-16</td></tr>
  <tr><td>edad</td><td>0.0537</td><td>0.0138</td><td>3.88</td><td>1.1e-04</td></tr>
  <tr><td><FactionIcon grupo="Cofradía-Navegante" :size="16" /> Navegante</td><td>16.4019</td><td>1.1771</td><td>13.93</td><td>&lt; 2e-16</td></tr>
  <tr><td><FactionIcon grupo="Bene Gesserit" :size="16" /> Bene G.</td><td>−6.7196</td><td>0.9630</td><td>−6.98</td><td>4.0e-12</td></tr>
  <tr><td><FactionIcon grupo="Tleilaxu-Baila Caras" :size="16" /> Baila Caras</td><td>−1.8909</td><td>1.0895</td><td>−1.74</td><td class="warn">0.083</td></tr>
</tbody></table>

<div class="text-sm mt-2">

$R^2_{adj} = 0.9336$ - $F_{24,\,2175} = 1289.5$ - AIC = 14 792.9

</div>
<div v-click class="text-sm muted">

Prueba F anidada: `planeta_natal`, `ocupacion` y `destiltraje` no aportan ($F = 0.87$, $p = 0.566$).

</div>
</div>
<div>

### <span class="log">glm</span>

<table class="compact"><tbody>
  <tr><th></th><th>Estimación</th><th>Err. est.</th><th>z</th><th>OR</th></tr>
  <tr><td>especia</td><td>0.2692</td><td>0.0280</td><td>9.63</td><td>1.3089</td></tr>
  <tr><td>anios_arrakis</td><td>0.1187</td><td>0.0129</td><td>9.18</td><td>1.1260</td></tr>
  <tr><td>Trab. especia</td><td>1.6141</td><td>0.3181</td><td>5.07</td><td>5.0232</td></tr>
  <tr><td><FactionIcon grupo="Bene Gesserit" :size="16" /> Bene G.</td><td>−1.3372</td><td>0.5316</td><td>−2.52</td><td>0.2626</td></tr>
  <tr><td><FactionIcon grupo="Cofradía-Navegante" :size="16" /> Navegante</td><td>1.0277</td><td>0.5202</td><td>1.98</td><td>2.7947</td></tr>
  <tr><td><FactionIcon grupo="Tleilaxu-Baila Caras" :size="16" /> Baila Caras</td><td>1.2644</td><td>0.5137</td><td>2.46</td><td>3.5411</td></tr>
</tbody></table>

<Definition term="Devianza" en="deviance" color="log">

$D = -2\big[\ell(\hat{\boldsymbol\beta}) - \ell_{\text{saturado}}\big]$; con $y$ binaria, $\ell_{\text{saturado}} = 0$. Nula (solo intercepto): 2&nbsp;755.2; modelo: 1&nbsp;110.7.

</Definition>

<Definition term="AIC" en="criterio de información de Akaike">

$\text{AIC} = -2\ell(\hat{\boldsymbol\beta}) + 2p$: ajuste menos complejidad, menor es mejor. Aquí: 1&nbsp;160.7.

</Definition>
<div v-click class="text-sm muted">

Razón de verosimilitudes: $\chi^2_{24} = 1644.5$, $p < 2.2\times10^{-16}$. Fisher scoring: <span class="ok">6 iteraciones</span>.

</div>
</div>
</div>

<!--
40:30-43:00 (2 min 30 s). En glm se usa z (no t) porque la inferencia es asintótica. AIC = 1 110.7 + 2 × 25 = 1 160.7. Baila Caras tiene efecto verdadero −4 en la lineal, pero con este ruido y 139 personas no alcanza significancia (p = 0.083): ausencia de evidencia no es evidencia de ausencia.
-->

---

# Coeficientes verdaderos vs. estimados

<div class="grid grid-cols-2 gap-8">
<div>

### <span class="lin">Lineal</span> - `melange_sangre`

<table class="compact"><tbody>
  <tr><th>Término</th><th>Verdadero</th><th>Estimado</th><th>Err. est.</th></tr>
  <tr><td>Intercepto</td><td>8.00</td><td>6.907</td><td>1.360</td></tr>
  <tr><td>especia</td><td>3.20</td><td>3.254</td><td>0.040</td></tr>
  <tr><td>anios_arrakis</td><td>0.45</td><td>0.458</td><td>0.022</td></tr>
  <tr><td>horas_sol</td><td>0.80</td><td>0.821</td><td>0.086</td></tr>
  <tr><td>agua_l_dia</td><td>−1.50</td><td>−1.574</td><td>0.174</td></tr>
  <tr><td>edad</td><td>0.05</td><td>0.054</td><td>0.014</td></tr>
  <tr><td><FactionIcon grupo="Bene Gesserit" :size="16" /> Bene Gesserit</td><td>−8.00</td><td>−6.720</td><td>0.963</td></tr>
  <tr><td><FactionIcon grupo="Cofradía-Agente" :size="16" /> Cofradía-Agente</td><td>6.00</td><td>6.993</td><td>1.002</td></tr>
  <tr><td><FactionIcon grupo="Cofradía-Navegante" :size="16" /> Cofradía-Navegante</td><td>15.00</td><td>16.402</td><td>1.177</td></tr>
  <tr><td><FactionIcon grupo="Tleilaxu-Ghola" :size="16" /> Tleilaxu-Ghola</td><td>5.00</td><td>5.998</td><td>1.039</td></tr>
  <tr><td><FactionIcon grupo="Tleilaxu-Baila Caras" :size="16" /> Baila Caras</td><td>−4.00</td><td>−1.891</td><td>1.090</td></tr>
</tbody></table>

</div>
<div>

### <span class="log">Logística</span> - `ojos_ibad`

<table class="compact"><tbody>
  <tr><th>Término</th><th>Verdadero</th><th>Estimado</th><th>Err. est.</th></tr>
  <tr><td>Intercepto</td><td>−5.20</td><td>−4.829</td><td>0.715</td></tr>
  <tr><td>especia</td><td>0.30</td><td>0.269</td><td>0.028</td></tr>
  <tr><td>anios_arrakis</td><td>0.12</td><td>0.119</td><td>0.013</td></tr>
  <tr><td>Trab. especia</td><td>1.30</td><td>1.614</td><td>0.318</td></tr>
  <tr><td><FactionIcon grupo="Bene Gesserit" :size="16" /> Bene Gesserit</td><td>−1.20</td><td>−1.337</td><td>0.532</td></tr>
  <tr><td><FactionIcon grupo="Cofradía-Navegante" :size="16" /> Cofradía-Navegante</td><td>1.00</td><td>1.028</td><td>0.520</td></tr>
  <tr><td><FactionIcon grupo="Tleilaxu-Baila Caras" :size="16" /> Baila Caras</td><td>1.50</td><td>1.264</td><td>0.514</td></tr>
</tbody></table>

<div v-click class="card mt-4 text-sm" style="border-color: var(--c-ok)">
En ambos modelos, los <strong>25 coeficientes verdaderos</strong> (incluidos los 0) caen dentro de su IC 95 %.
</div>

</div>
</div>

<p v-click class="text-sm muted mt-2">Las diferencias son ruido muestral (σ = 7 en la lineal) y el truncamiento en 0 de 48 valores de melange. Con datos reales nunca tendríamos la columna «Verdadero».</p>

<!--
43:00-44:00 (1 min). Columna en_IC95 de reg_lin.R y reg_log.R: todo TRUE. Las variables más precisas (especia, años) son las de mayor variación y menor error estándar. Las dummies de grupos pequeños (116 a 192 personas) tienen errores estándar grandes.
-->

---

# Tres implementaciones, un mismo resultado

| Modelo | Coeficiente | Python propia | scikit-learn | R |
|---|---|---:|---:|---:|
| <span class="lin">Lineal</span> | Intercepto | 6.9074 | 6.9074 | 6.9074 |
| | especia | 3.2540 | 3.2540 | 3.2540 |
| | <FactionIcon grupo="Cofradía-Navegante" :size="16" /> Navegante | 16.4019 | 16.4019 | 16.4019 |
| | $R^2$ | 0.9343 | 0.9343 | 0.9343 |
| <span class="log">Logística</span> | Intercepto | −4.8286 | −4.8286 - <span class="warn">−4.6952 (L2)</span> | −4.8286 |
| | especia | 0.2692 | 0.2692 - <span class="warn">0.2745 (L2)</span> | 0.2692 |
| | Trab. especia | 1.6141 | 1.6141 - <span class="warn">1.4281 (L2)</span> | 1.6141 |
| | Pasos | 3 728 (GD) - 6 (IRLS) | 6 (Newton) | 6 (IRLS) |

<div v-click class="mt-5 card" style="border-color: var(--c-ok)">
<span class="ok font-bold">Conclusión de la demo:</span> máxima diferencia frente a scikit-learn (C=∞): 3.3e−12 (lineal) y 4.2e−05 (logística), < 1e−3 en los 25 coeficientes. Las diferencias vienen de <strong>decisiones de configuración</strong> (regularización, optimizador, escala, tolerancia), no de las matemáticas.
</div>

<!--
44:00-45:00 (1 min). Cerrar la demo.
-->

---
layout: section
---

<div class="num">05</div>

# Cierre


---

# ¿Cuándo usar cada herramienta?

<div class="grid grid-cols-2 gap-6 mt-6">
<div v-click class="card" style="border-top: 3px solid var(--c-lin)">

### Python

- Ciencia de datos y **prototipado**
- Integración con pipelines de ML (`sklearn`, `pandas`)
- Pensado para **predicción**

</div>
<div v-click class="card" style="border-top: 3px solid var(--c-log)">

### R

- **Inferencia estadística** y econometría
- Salida inferencial completa por defecto
- Pensado para **explicación**

</div>
</div>

<div v-click class="grid grid-cols-3 gap-4 mt-8 text-sm">
  <div class="card"><span class="lin font-bold">Lineal:</span> MCO tiene solución cerrada y es MELI bajo Gauss-Márkov.</div>
  <div class="card"><span class="log font-bold">Logística:</span> MLE convexo, sin forma cerrada; se resuelve iterando.</div>
  <div class="card"><span class="ok font-bold">Ambas:</span> evitar colinealidad perfecta, controlar confusores, elegir referencia y comparar con la línea base.</div>
</div>

<!--
45:00-46:30 (1 min 30 s). Conclusiones.
-->

---

# Glosario (1/2): estimación lineal

<div class="grid grid-cols-3 gap-4 glos">
<div>

| Término | Definición |
|---|---|
| **MCO** (OLS) | $\hat{\boldsymbol\beta} = \arg\min \sum e_i^2$ |
| **Residuo** | $e_i = y_i - \hat y_i$ |
| **Ecuación normal** | $X^\top X\hat{\boldsymbol\beta} = X^\top\mathbf y$ |
| **Estimador insesgado** | $\mathbb{E}[\hat{\boldsymbol\beta} \mid X] = \boldsymbol\beta$ |
| **MELI / BLUE** | menor varianza entre los lineales insesgados |
| **Exogeneidad** | $\mathbb{E}(\mathbf u \mid X) = \mathbf 0$ |

</div>
<div>

| Término | Definición |
|---|---|
| **Homocedasticidad** | $\operatorname{Var}(\mathbf u \mid X) = \sigma^2 I$ |
| **Rango completo** | $\operatorname{rango}(X) = p$ |
| **Multicolinealidad** | $X\mathbf c \approx \mathbf 0$ (perfecta: $= \mathbf 0$) |
| **Variable dummy** | $d_{ij} = \mathbb{1}[x_i = \text{nivel } j]$ |
| **Categoría de referencia** | nivel sin dummy; $\beta_j$ se lee frente a él |
| **Variable de confusión** | causa $X$ y $Y$; omitirla sesga $\hat\beta$ |

</div>
<div>

| Término | Definición |
|---|---|
| **R²** | $1 - SS_{res}/SS_{tot}$ |
| **R² ajustado** | $1 - (1 - R^2)\frac{n-1}{n-k-1}$ |
| **Hessiana** | $H = \nabla^2 J$ |
| **Convexidad** | $H \succeq 0$: mínimo local = global |
| **Regularización L2** | $J + \frac{\lambda}{2}\lVert\boldsymbol\beta\rVert^2$ |

</div>
</div>

<style>
.glos table { font-size: 0.68rem; }
.glos td, .glos th { padding: 0.28rem 0.4rem; vertical-align: top; }
.glos td:first-child { white-space: nowrap; color: var(--c-lin); }
</style>

<!--
46:30-47:00 (30 s). Diapositiva de consulta: se deja visible si alguien pregunta por un término.
-->

---

# Glosario (2/2): logística y evaluación

<div class="grid grid-cols-3 gap-4 glos">
<div>

| Término | Definición |
|---|---|
| **Momios** (odds) | $p/(1-p)$ |
| **Log-odds** | $\ln\frac{p}{1-p}$ |
| **Logit** | $\operatorname{logit}(p) = \ln\frac{p}{1-p} = \sigma^{-1}(p)$ |
| **Odds ratio** | $e^{\beta_j} = \frac{\text{odds}(\mathbf x + \mathbf e_j)}{\text{odds}(\mathbf x)}$ |
| **GLM** | $g(\mathbb{E}[Y \mid X]) = X\boldsymbol\beta$ |
| **Función de enlace** | $g$; en la logística, logit |

</div>
<div>

| Término | Definición |
|---|---|
| **Familia binomial** | $Y \mid X \sim \text{Bernoulli}(p)$ |
| **Verosimilitud** | $L(\boldsymbol\beta) = \prod p_i^{y_i}(1-p_i)^{1-y_i}$ |
| **MLE** | $\arg\max_{\boldsymbol\beta} L(\boldsymbol\beta)$ |
| **Log-loss** | $-\frac1n\sum[y\ln p\;+$<br>$(1-y)\ln(1-p)]$ |
| **IRLS / Fisher** | $\boldsymbol\beta \leftarrow (X^\top WX)^{-1}X^\top W\mathbf z$ |

</div>
<div>

| Término | Definición |
|---|---|
| **Devianza** | $-2\ell(\hat{\boldsymbol\beta})$ (binaria) |
| **AIC** | $-2\ell(\hat{\boldsymbol\beta}) + 2p$ |
| **Precisión** | $VP/(VP + FP)$ |
| **Recall** | $VP/(VP + FN)$ |
| **ROC-AUC** | $P(\hat p_{+} > \hat p_{-})$ |

</div>
</div>

<style>
.glos table { font-size: 0.68rem; }
.glos td, .glos th { padding: 0.28rem 0.4rem; vertical-align: top; }
.glos td:first-child { white-space: nowrap; color: var(--c-log); }
</style>

<!--
47:00 (consulta). Pasar directo a preguntas.
-->

---
layout: center
class: text-center
---

<h1 class="preguntas" v-motion
    :initial="{ opacity: 0, y: 40, scale: 0.96 }"
    :enter="{ opacity: 1, y: 0, scale: 1, transition: { duration: 900, delay: 150 } }">
  ¿Preguntas?
</h1>

<p class="muted" v-motion :initial="{ opacity: 0 }" :enter="{ opacity: 1, transition: { delay: 900, duration: 600 } }">
  No, no hay, adiós.
</p>

<style>
.preguntas {
  font-size: 9rem !important; line-height: 1 !important; font-weight: 800 !important; letter-spacing: -0.04em !important;
  background: linear-gradient(100deg, var(--c-lin) 10%, var(--c-text) 50%, var(--c-log) 90%);
  -webkit-background-clip: text; background-clip: text; color: transparent !important;
  margin-bottom: 1.5rem !important;
}
</style>

<!--
47:00-50:00 (3 min). Preguntas probables: ¿por qué no meter facción y subfacción a la vez? (rango incompleto, NA en R) ¿qué pasa con la colinealidad entre grupo y planeta natal? (errores estándar grandes) ¿por qué no usar MSE en logística? (no convexa con sigmoide) ¿cómo elegir el umbral? (curvas ROC y PR, costos) ¿por qué la referencia es Fremen? (grupo más grande, estimaciones más estables)
-->

---
layout: center
class: text-center
---

<img src="/img/kahoot.png" alt="Código QR de Kahoot" class="kahoot" />

<style>
.kahoot { height: 30rem; width: auto; margin: 0 auto; border-radius: 1rem; }
</style>
