'''Genera slidev/data/censo.ts a partir de datos/censo_arrakis.csv.'''
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score

from reg_lin import RegresionLinealMultiple, RegresionLinealSimple, agregar_grupo, codificar
from reg_log import RegresionLogistica, RegresionLogisticaIRLS

RAIZ = Path(__file__).resolve().parents[2]
censo = pd.read_csv(RAIZ / 'datos' / 'censo_arrakis.csv')
x = censo['especia_mg_dia'].to_numpy()
y_lin = censo['melange_sangre'].to_numpy()
y_log = censo['ojos_ibad'].to_numpy()
X = codificar(censo.drop(columns = ['melange_sangre', 'ojos_ibad']))

# Ajustes univariados con las implementaciones propias
simple = RegresionLinealSimple()
simple.fit(x, y_lin)
uni_log = RegresionLogistica(lr = 1.0, tol = 1e-7)
uni_log.fit(x.reshape(-1, 1), y_log)

# Modelos completos: lineal (ecuación normal), logística por GD e IRLS
lineal = RegresionLinealMultiple()
lineal.fit(X, y_lin)
gd = RegresionLogistica(lr = 1.0, tol = 1e-7)
gd.fit(X, y_log)
irls = RegresionLogisticaIRLS(tol = 1e-7)
irls.fit(X, y_log)
prob = gd.predict_proba(X)

puntos = pd.DataFrame({'especia': x, 'melange': y_lin, 'ibad': y_log, 'p': np.round(prob, 5)})


def muestrear(historial: dict[str, list[float]], n_puntos: int = 160) -> list[dict]:

    # Iteraciones espaciadas en escala log para graficar sin miles de puntos
    total = len(historial['log_loss'])
    indices = np.unique(np.round(np.geomspace(1, total, n_puntos)).astype(int))

    return [{'iter': int(i), 'loss': historial['log_loss'][i - 1], 'grad': historial['norma_gradiente'][i - 1]}
            for i in indices]


con_grupo = agregar_grupo(censo)
resumen = con_grupo.groupby('grupo').agg(
    n = ('ojos_ibad', 'size'), ibad = ('ojos_ibad', 'mean'), especia = ('especia_mg_dia', 'mean'))
coef_lin = lineal.coeficientes()
coef_log = gd.coeficientes()
grupos = [{'grupo': g, 'n': int(f.n), 'ibad': round(float(f.ibad), 4), 'especia': round(float(f.especia), 2),
           'b_lin': round(float(coef_lin.get(f'grupo_{g}', 0.0)), 4),
           'b_log': round(float(coef_log.get(f'grupo_{g}', 0.0)), 4)}
          for g, f in resumen.iterrows()]

ajuste = {
    'lineal': {'b0': round(simple.b0, 4), 'b1': round(simple.b1, 4)},
    'logistica': {'b0': round(float(uni_log.b[0]), 4), 'b1': round(float(uni_log.b[1]), 4),
                  'logloss': round(RegresionLogistica.log_loss(y_log, uni_log.predict_proba(x.reshape(-1, 1))), 4),
                  'iteraciones': uni_log.n_iter},
}
evaluacion = {
    'auc': round(float(roc_auc_score(y_log, prob)), 4),
    'ap': round(float(average_precision_score(y_log, prob)), 4),
    'prevalencia': round(float(y_log.mean()), 4),
}
convergencia = {
    'gd': muestrear(gd.historial), 'irls': muestrear(irls.historial),
    'iter_gd': gd.n_iter, 'iter_irls': irls.n_iter, 'logloss_min': irls.historial['log_loss'][-1],
}


def js(objeto) -> str:

    return json.dumps(objeto, separators = (',', ':'), ensure_ascii = False)


salida = RAIZ / 'slidev' / 'data' / 'censo.ts'
salida.write_text(
    '// Generado por demo/python/exportar_slidev.py desde datos/censo_arrakis.csv\n'
    '// p: probabilidad predicha por el modelo logístico completo (implementación propia)\n'
    'export interface Fila { especia: number; melange: number; ibad: number; p: number }\n'
    f'export const datos: Fila[] = {js(puntos.to_dict("records"))}\n'
    '// Ajustes univariados (implementación propia): melange ~ especia, ibad ~ especia\n'
    f'export const ajuste = {js(ajuste)} as const\n'
    '// Resumen por grupo y coeficientes del modelo completo (referencia: Fremen)\n'
    f'export const grupos = {js(grupos)}\n'
    '// AUC y precisión promedio del modelo logístico completo\n'
    f'export const evaluacion = {js(evaluacion)} as const\n'
    '// Log-loss y norma del gradiente por iteración: descenso de gradiente frente a IRLS\n'
    f'export const convergencia = {js(convergencia)}\n',
    encoding = 'utf-8')
print(pd.DataFrame({'Archivo': [str(salida.relative_to(RAIZ))], 'Filas': [len(puntos)],
                    'AUC': [evaluacion['auc']], 'AP': [evaluacion['ap']],
                    'Iteraciones GD': [gd.n_iter], 'Iteraciones IRLS': [irls.n_iter]}).to_string(index = False))
