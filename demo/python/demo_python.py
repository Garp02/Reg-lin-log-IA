'''Demo: implementaciones propias frente a scikit-learn con el censo de Arrakis.'''
import warnings
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import (accuracy_score, average_precision_score, confusion_matrix, log_loss,
                             precision_score, recall_score, roc_auc_score)

from reg_lin import REFERENCIAS, RegresionLinealMultiple, RegresionLinealSimple, agregar_grupo, codificar
from reg_log import RegresionLogistica, RegresionLogisticaIRLS

pd.set_option('display.width', 120)
RAIZ = Path(__file__).resolve().parents[2]
censo = pd.read_csv(RAIZ / 'datos' / 'censo_arrakis.csv')

X = codificar(censo.drop(columns = ['melange_sangre', 'ojos_ibad']))
y_lin = censo['melange_sangre'].to_numpy()
y_log = censo['ojos_ibad'].to_numpy()
x_especia = censo['especia_mg_dia'].to_numpy()

# Coeficientes con los que se generaron los datos (diccionario_censo_arrakis.md); el resto vale 0
VERDADEROS_LIN = {'Intercepto': 8.0, 'especia_mg_dia': 3.2, 'anios_arrakis': 0.45,
                  'horas_sol': 0.8, 'agua_l_dia': -1.5, 'edad': 0.05,
                  'grupo_Bene Gesserit': -8.0, 'grupo_Cofradía-Agente': 6.0,
                  'grupo_Cofradía-Navegante': 15.0, 'grupo_Tleilaxu-Ghola': 5.0,
                  'grupo_Tleilaxu-Baila Caras': -4.0}
VERDADEROS_LOG = {'Intercepto': -5.2, 'especia_mg_dia': 0.30, 'anios_arrakis': 0.12,
                  'ocupacion_Trabajador de especia': 1.3, 'grupo_Bene Gesserit': -1.2,
                  'grupo_Cofradía-Navegante': 1.0, 'grupo_Tleilaxu-Baila Caras': 1.5}


def cronometrar(funcion, repeticiones: int = 20) -> float:

    # Mediana en milisegundos
    tiempos = []
    for _ in range(repeticiones):
        inicio = perf_counter()
        funcion()
        tiempos.append((perf_counter() - inicio) * 1000)

    return float(np.median(tiempos))


def ajustar(modelo, X, y):

    modelo.fit(X, y)

    return modelo


def titulo(texto: str) -> None:

    print(f'\n{"=" * 78}\n{texto}\n{"=" * 78}')


# ------------------------------------------------------------------ datos
titulo('DATOS  |  censo_arrakis.csv')
print(pd.DataFrame({
    'Valor': [len(censo), X.shape[1] + 1, f'{y_log.mean():.4f}', f'{1 - y_log.mean():.4f}'],
}, index = ['Habitantes', 'Coeficientes (con intercepto)', 'Proporción ojos_ibad = 1',
            'Línea base (predecir siempre 0)']).to_string())
print()
print(pd.DataFrame({'Referencia': REFERENCIAS}).to_string())

# --------------------------------------------- rango completo: faccion + subfaccion
titulo('RANGO COMPLETO  |  faccion + subfaccion frente a grupo')

X_colineal = codificar(censo.drop(columns = ['melange_sangre', 'ojos_ibad']),
                       {'faccion': 'Fremen', 'subfaccion': 'Ninguna', 'planeta_natal': 'Arrakis',
                        'ocupacion': 'Comerciante', 'destiltraje': 'No'})
X_colineal_aum = np.hstack((np.ones((len(X_colineal), 1)), X_colineal.to_numpy()))
X_aum = np.hstack((np.ones((len(X), 1)), X.to_numpy()))
print(pd.DataFrame({
    'Columnas': [X_colineal_aum.shape[1], X_aum.shape[1]],
    'Rango': [np.linalg.matrix_rank(X_colineal_aum), np.linalg.matrix_rank(X_aum)],
    'Número de condición de XᵀX': [np.linalg.cond(X_colineal_aum.T @ X_colineal_aum),
                                    np.linalg.cond(X_aum.T @ X_aum)],
}, index = ['faccion + subfaccion', 'grupo']).to_string(float_format = lambda v: f'{v:.3g}'))

combinaciones = pd.DataFrame({
    'Máx |combinación|': [
        np.max(np.abs(X_colineal['subfaccion_Agente'] + X_colineal['subfaccion_Navegante']
                      - X_colineal['faccion_Cofradía'])),
        np.max(np.abs(X_colineal['subfaccion_Ghola'] + X_colineal['subfaccion_Baila Caras']
                      - X_colineal['faccion_Tleilaxu'])),
    ],
}, index = ['Agente + Navegante - Cofradía', 'Ghola + Baila Caras - Tleilaxu'])
print()
print(combinaciones.to_string())

# ------------------------------------------- lineal univariada: sumatorias vs matricial
titulo('LINEAL UNIVARIADA  |  melange_sangre ~ especia_mg_dia')

simple = RegresionLinealSimple()
simple.fit(x_especia, y_lin)
matricial = ajustar(RegresionLinealMultiple(), x_especia.reshape(-1, 1), y_lin)
sk_simple = LinearRegression().fit(x_especia.reshape(-1, 1), y_lin)

print(pd.DataFrame({
    'Sumatorias': [simple.b0, simple.b1, simple.r2_score(x_especia, y_lin),
                   cronometrar(lambda: RegresionLinealSimple().fit(x_especia, y_lin))],
    'Matricial': [*matricial.b, matricial.r2_score(x_especia.reshape(-1, 1), y_lin),
                  cronometrar(lambda: ajustar(RegresionLinealMultiple(), x_especia.reshape(-1, 1), y_lin))],
    'sklearn': [sk_simple.intercept_, sk_simple.coef_[0], sk_simple.score(x_especia.reshape(-1, 1), y_lin),
                cronometrar(lambda: LinearRegression().fit(x_especia.reshape(-1, 1), y_lin))],
}, index = ['b0', 'b1', 'R²', 'Tiempo (ms)']).round(6).to_string())

# ------------------------------------------------------------ lineal múltiple
titulo('LINEAL MÚLTIPLE  |  melange_sangre ~ todas (ecuación normal vs sklearn)')

lineal = ajustar(RegresionLinealMultiple(), X, y_lin)
sk_lin = LinearRegression().fit(X, y_lin)
b_sk_lin = np.concatenate(([sk_lin.intercept_], sk_lin.coef_))

tabla_lin = pd.DataFrame({
    'Verdadero': [VERDADEROS_LIN.get(nombre, 0.0) for nombre in lineal.nombres],
    'Propia': lineal.b,
    'sklearn': b_sk_lin,
    '|Propia - sklearn|': np.abs(lineal.b - b_sk_lin),
}, index = lineal.nombres)
print(tabla_lin.round(4).to_string())

n, p = X.shape
r2 = lineal.r2_score(X, y_lin)
y_gorro = lineal.predict(X)
ss_tot = np.sum((y_lin - y_lin.mean()) ** 2)
ss_reg = np.sum((y_gorro - y_lin.mean()) ** 2)
ss_res = np.sum((y_lin - y_gorro) ** 2)
print()
print(pd.DataFrame({
    'Propia': [r2, 1 - (1 - r2) * (n - 1) / (n - p - 1),
               np.sqrt(np.mean((y_lin - y_gorro) ** 2)),
               cronometrar(lambda: ajustar(RegresionLinealMultiple(), X, y_lin))],
    'sklearn': [sk_lin.score(X, y_lin), np.nan,
                np.sqrt(np.mean((y_lin - sk_lin.predict(X)) ** 2)),
                cronometrar(lambda: LinearRegression().fit(X, y_lin))],
}, index = ['R²', 'R² ajustado', 'RMSE', 'Tiempo (ms)']).round(4).to_string())

print()
print(pd.DataFrame({
    'Valor': [ss_tot, ss_reg, ss_res, ss_reg + ss_res - ss_tot, ss_reg / ss_tot],
}, index = ['SS_tot', 'SS_reg', 'SS_res', 'SS_reg + SS_res - SS_tot', 'SS_reg / SS_tot']).round(4).to_string())

# ------------------------------------------------------------------ logística
titulo('LOGÍSTICA  |  ojos_ibad ~ todas')

logistica = RegresionLogistica(lr = 1.0, tol = 1e-7)
inicio = perf_counter()
logistica.fit(X, y_log)
t_propia = (perf_counter() - inicio) * 1000

irls = RegresionLogisticaIRLS(tol = 1e-7)
inicio = perf_counter()
irls.fit(X, y_log)
t_irls = (perf_counter() - inicio) * 1000

sk_sin = LogisticRegression(C = np.inf, solver = 'newton-cholesky').fit(X, y_log)
sk_l2 = LogisticRegression(solver = 'newton-cholesky').fit(X, y_log)
b_sk_sin = np.concatenate((sk_sin.intercept_, sk_sin.coef_.ravel()))
b_sk_l2 = np.concatenate((sk_l2.intercept_, sk_l2.coef_.ravel()))

tabla_log = pd.DataFrame({
    'Verdadero': [VERDADEROS_LOG.get(nombre, 0.0) for nombre in logistica.nombres],
    'Propia (GD)': logistica.b,
    'Propia (IRLS)': irls.b,
    'sklearn C=inf': b_sk_sin,
    'sklearn L2 C=1': b_sk_l2,
    '|GD - C=inf|': np.abs(logistica.b - b_sk_sin),
    'Odds ratio': np.exp(logistica.b),
}, index = logistica.nombres)
print(tabla_log.round(4).to_string())

print()
t_sin = cronometrar(lambda: LogisticRegression(C = np.inf, solver = 'newton-cholesky').fit(X, y_log))
t_l2 = cronometrar(lambda: LogisticRegression(solver = 'newton-cholesky').fit(X, y_log))
print(pd.DataFrame({
    'Propia (GD)': [logistica.n_iter, round(t_propia, 2)],
    'Propia (IRLS)': [irls.n_iter, round(t_irls, 2)],
    'sklearn C=inf': [sk_sin.n_iter_[0], round(t_sin, 2)],
    'sklearn L2 C=1': [sk_l2.n_iter_[0], round(t_l2, 2)],
}, index = ['Iteraciones', 'Tiempo (ms)'], dtype = object).to_string())

# lbfgs (solver por defecto) con variables sin escalar
with warnings.catch_warnings(record = True) as avisos:
    warnings.simplefilter('always', ConvergenceWarning)
    sk_lbfgs = LogisticRegression(C = np.inf).fit(X, y_log)
b_lbfgs = np.concatenate((sk_lbfgs.intercept_, sk_lbfgs.coef_.ravel()))
print()
print(pd.DataFrame({
    'lbfgs por defecto (sin escalar)': [sk_lbfgs.n_iter_[0], 'No' if avisos else 'Sí',
                                        np.max(np.abs(b_lbfgs - b_sk_sin))],
}, index = ['Iteraciones', '¿Convergió?', 'Máx |b - b_newton|']).to_string())

# ------------------------------------------------------ convergencia GD vs IRLS
titulo('CONVERGENCIA  |  log-loss y norma del gradiente por iteración')

# historial[t]: valores después de t pasos
pasos = [0, 1, 2, 4, 6, 10, 100, 1000, logistica.n_iter]
print(pd.DataFrame({
    'Pasos': pasos,
    'GD log-loss': [logistica.historial['log_loss'][t] for t in pasos],
    'GD |grad|': [logistica.historial['norma_gradiente'][t] for t in pasos],
    'IRLS log-loss': [irls.historial['log_loss'][min(t, irls.n_iter)] for t in pasos],
    'IRLS |grad|': [irls.historial['norma_gradiente'][min(t, irls.n_iter)] for t in pasos],
}).to_string(index = False, float_format = lambda v: f'{v:.3e}'))

# ------------------------------------------------------------------ métricas
titulo('MÉTRICAS DE CLASIFICACIÓN  |  umbral 0.5, en la muestra de ajuste')

probabilidades = {
    'Propia (GD)': logistica.predict_proba(X),
    'sklearn C=inf': sk_sin.predict_proba(X)[:, 1],
    'sklearn L2 C=1': sk_l2.predict_proba(X)[:, 1],
}
metricas = {}
for nombre, prob in probabilidades.items():
    pred = (prob >= 0.5).astype(int)
    metricas[nombre] = {
        'Exactitud': accuracy_score(y_log, pred),
        'Línea base': 1 - y_log.mean(),
        'Precisión': precision_score(y_log, pred),
        'Recall': recall_score(y_log, pred),
        'ROC-AUC': roc_auc_score(y_log, prob),
        'Precisión promedio (AP)': average_precision_score(y_log, prob),
        'Log-loss': log_loss(y_log, prob),
    }
print(pd.DataFrame(metricas).round(4).to_string())

print('\nMatriz de confusión (modelo propio)')
print(pd.DataFrame(confusion_matrix(y_log, logistica.predict(X)),
                   index = ['Real 0', 'Real 1'], columns = ['Pred 0', 'Pred 1']).to_string())

# ------------------------------------------------------- variable de confusión
titulo('CONFUSIÓN  |  ¿el grupo causa los ojos Ibad?')

con_grupo = agregar_grupo(censo)
print(con_grupo.groupby('grupo').agg(
    habitantes = ('ojos_ibad', 'size'),
    prop_ojos_ibad = ('ojos_ibad', 'mean'),
    especia_media = ('especia_mg_dia', 'mean'),
    anios_arrakis_medio = ('anios_arrakis', 'mean'),
).round(3).sort_values('prop_ojos_ibad', ascending = False).to_string())

columnas_grupo = [c for c in X.columns if c.startswith('grupo_')]
solo_grupo = RegresionLogisticaIRLS(tol = 1e-7)
solo_grupo.fit(X[columnas_grupo], y_log)
print('\nCoeficientes de grupo (referencia: Fremen)')
print(pd.DataFrame({
    'Solo grupo': solo_grupo.coeficientes()[columnas_grupo],
    'Modelo completo': logistica.coeficientes()[columnas_grupo],
    'Verdadero': [VERDADEROS_LOG.get(c, 0.0) for c in columnas_grupo],
}).round(4).to_string())

# ----------------------------------------------- vistas univariadas (diapositivas)
titulo('VISTA UNIVARIADA  |  modelos con especia_mg_dia como única variable')

uni_log = RegresionLogistica(lr = 1.0, tol = 1e-7)
uni_log.fit(x_especia.reshape(-1, 1), y_log)
print(pd.DataFrame({
    'melange_sangre ~ especia': [simple.b0, simple.b1, simple.r2_score(x_especia, y_lin), np.nan, np.nan],
    'ojos_ibad ~ especia': [*uni_log.b, np.nan, uni_log.n_iter,
                            RegresionLogistica.log_loss(y_log, uni_log.predict_proba(x_especia.reshape(-1, 1)))],
}, index = ['b0', 'b1', 'R²', 'Iteraciones GD', 'Log-loss']).round(4).to_string())

b0_log, b1_log = uni_log.b
print()
print(pd.DataFrame({
    'Valor': [-b0_log / b1_log, np.exp(b1_log), b1_log / 4],
}, index = ['Frontera p = 0.5 (mg/día)', 'Odds ratio por mg', 'Efecto marginal máximo b1/4']).round(4).to_string())

especia_ejemplo = np.array([2.0, 5.0, 10.0, 15.0])
p_ejemplo = uni_log.predict_proba(especia_ejemplo.reshape(-1, 1))
print()
print(pd.DataFrame({
    'especia_mg_dia': especia_ejemplo,
    'melange esperada': simple.predict(especia_ejemplo),
    'P(ojos Ibad)': p_ejemplo,
    'Momios p/(1-p)': p_ejemplo / (1 - p_ejemplo),
}).round(3).to_string(index = False))

# --------------------------------------------------------------- verificación
titulo('VERIFICACIÓN  |  máxima diferencia entre implementaciones')

print(pd.DataFrame({
    'Máx |diferencia|': [np.max(np.abs(lineal.b - b_sk_lin)),
                         np.max(np.abs(logistica.b - b_sk_sin)),
                         np.max(np.abs(irls.b - b_sk_sin))],
}, index = ['Lineal: propia vs sklearn', 'Logística: GD vs sklearn C=inf',
            'Logística: IRLS vs sklearn C=inf']).to_string(float_format = lambda v: f'{v:.2e}'))
