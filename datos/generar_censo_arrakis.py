'''Censo de Arrakis: datos sintéticos con coeficientes verdaderos conocidos.

Regresión lineal:    melange_sangre (ng/mL)
Regresión logística: ojos_ibad (1 = ojos azul sobre azul)

Para modelar se usa `grupo` (facción + subfacción), no las dos columnas juntas:
las subfacciones agotan su facción y sus dummies serían colineales.
'''
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(10191)  # año de la llegada de los Atreides a Arrakis
n = 2200

# ------------------------------------------------------------ grupos
# grupo: (facción, subfacción, probabilidad)
GRUPOS = {
    'Fremen':                   ('Fremen', 'Ninguna', 0.28),
    'Atreides':                 ('Atreides', 'Ninguna', 0.14),
    'Harkonnen':                ('Harkonnen', 'Ninguna', 0.14),
    'Imperial':                 ('Imperial', 'Ninguna', 0.10),
    'Bene Gesserit':            ('Bene Gesserit', 'Ninguna', 0.09),
    'Cofradía-Agente':          ('Cofradía', 'Agente', 0.07),
    'Cofradía-Navegante':       ('Cofradía', 'Navegante', 0.05),
    'Tleilaxu-Ghola':           ('Tleilaxu', 'Ghola', 0.06),
    'Tleilaxu-Baila Caras': ('Tleilaxu', 'Baila Caras', 0.07),
}
nombres = list(GRUPOS)
grupo = rng.choice(nombres, n, p = [g[2] for g in GRUPOS.values()])
faccion = np.array([GRUPOS[g][0] for g in grupo])
subfaccion = np.array([GRUPOS[g][1] for g in grupo])

planeta_tipico = {'Fremen': 'Arrakis', 'Atreides': 'Caladan', 'Harkonnen': 'Giedi Prime',
                  'Imperial': 'Kaitain', 'Cofradía': 'Ix', 'Bene Gesserit': 'Wallach IX',
                  'Tleilaxu': 'Tleilax'}
planetas = sorted(planeta_tipico.values())
prob_tipico = {'Fremen': 0.92, 'Atreides': 0.65, 'Harkonnen': 0.65, 'Imperial': 0.55,
               'Cofradía': 0.45, 'Bene Gesserit': 0.45, 'Tleilaxu': 0.75}
planeta_natal = np.array([
    planeta_tipico[f] if rng.random() < prob_tipico[f] else rng.choice(planetas)
    for f in faccion])

ocupaciones = ['Militar', 'Comerciante', 'Trabajador de especia', 'Erudito', 'Servicio']
p_ocup = {
    'Fremen':                   [0.30, 0.05, 0.40, 0.10, 0.15],
    'Atreides':                 [0.45, 0.15, 0.10, 0.10, 0.20],
    'Harkonnen':                [0.40, 0.15, 0.25, 0.05, 0.15],
    'Imperial':                 [0.55, 0.15, 0.05, 0.10, 0.15],
    'Bene Gesserit':            [0.05, 0.05, 0.00, 0.70, 0.20],
    'Cofradía-Agente':          [0.05, 0.55, 0.05, 0.30, 0.05],
    'Cofradía-Navegante':       [0.00, 0.10, 0.00, 0.60, 0.30],
    'Tleilaxu-Ghola':           [0.40, 0.05, 0.05, 0.30, 0.20],
    'Tleilaxu-Baila Caras': [0.25, 0.30, 0.10, 0.05, 0.30],
}
ocupacion = np.array([rng.choice(ocupaciones, p = p_ocup[g]) for g in grupo])

p_traje = np.where(faccion == 'Fremen', 0.95, np.where(ocupacion == 'Trabajador de especia', 0.6, 0.2))
destiltraje = np.where(rng.random(n) < p_traje, 'Si', 'No')

# ------------------------------------------------------------- numéricas
edad = np.clip(np.round(rng.normal(38, 14, n)), 16, 95).astype(int)
nativo = planeta_natal == 'Arrakis'
anios_arrakis = np.where(nativo, edad, np.minimum(edad - 15, np.round(rng.gamma(2.0, 3.0, n), 1)))
anios_arrakis = np.round(np.clip(anios_arrakis, 0.1, None), 1)

# Consumo base de especia (mg/día); los navegantes viven en gas de especia
base_especia = {'Fremen': 6.0, 'Atreides': 1.5, 'Harkonnen': 2.5, 'Imperial': 1.8,
                'Bene Gesserit': 3.0, 'Cofradía-Agente': 8.0, 'Cofradía-Navegante': 20.0,
                'Tleilaxu-Ghola': 4.0, 'Tleilaxu-Baila Caras': 2.5}
especia_mg_dia = np.round(np.vectorize(base_especia.get)(grupo)
                          * rng.lognormal(0, 0.45, n)
                          * np.where(ocupacion == 'Trabajador de especia', 1.6, 1.0), 2)

agua_l_dia = np.round(np.where(destiltraje == 'Si', 1.2, 3.0) + rng.gamma(2, 0.6, n), 2)
horas_sol = np.round(np.clip(rng.normal(np.where(faccion == 'Fremen', 5.5, 3.0), 1.8), 0, 12), 1)

# ---------------------------------------------- lineal: melange en sangre
# Efecto de grupo frente a Fremen (ng/mL)
EFECTO_LIN = {'Fremen': 0.0, 'Atreides': 0.0, 'Harkonnen': 0.0, 'Imperial': 0.0,
              'Bene Gesserit': -8.0,             # metabolizan la especia
              'Cofradía-Agente': 6.0,            # viajan en cruceros saturados de especia
              'Cofradía-Navegante': 15.0,        # inmersos en gas de especia
              'Tleilaxu-Ghola': 5.0,             # crecen en tanques axolotl
              'Tleilaxu-Baila Caras': -4.0}  # metabolismo mutable
melange_sangre = (8.0 + 3.2 * especia_mg_dia + 0.45 * anios_arrakis + 0.8 * horas_sol
                  - 1.5 * agua_l_dia + 0.05 * edad
                  + np.vectorize(EFECTO_LIN.get)(grupo)
                  + rng.normal(0, 7.0, n))
melange_sangre = np.round(np.clip(melange_sangre, 0, None), 2)

# ------------------------------------------- logística: ojos azul sobre azul
# Efecto de grupo frente a Fremen (log-odds)
EFECTO_LOG = {'Fremen': 0.0, 'Atreides': 0.0, 'Harkonnen': 0.0, 'Imperial': 0.0,
              'Bene Gesserit': -1.2,             # control del cuerpo
              'Cofradía-Agente': 0.0,
              'Cofradía-Navegante': 1.0,         # la especia satura también el iris
              'Tleilaxu-Ghola': 0.0,
              'Tleilaxu-Baila Caras': 1.5}   # imitan los ojos Ibad para infiltrarse
z = (-5.2 + 0.30 * especia_mg_dia + 0.12 * anios_arrakis
     + 1.3 * (ocupacion == 'Trabajador de especia')
     + np.vectorize(EFECTO_LOG.get)(grupo))
ojos_ibad = rng.binomial(1, 1 / (1 + np.exp(-z)))

df = pd.DataFrame({
    'faccion': faccion, 'subfaccion': subfaccion, 'planeta_natal': planeta_natal,
    'ocupacion': ocupacion, 'destiltraje': destiltraje, 'edad': edad,
    'anios_arrakis': anios_arrakis, 'especia_mg_dia': especia_mg_dia,
    'agua_l_dia': agua_l_dia, 'horas_sol': horas_sol,
    'melange_sangre': melange_sangre, 'ojos_ibad': ojos_ibad,
})

if __name__ == '__main__':
    salida = Path(__file__).resolve().parent / 'censo_arrakis.csv'
    df.to_csv(salida, index = False)
    resumen = df.assign(grupo = grupo).groupby('grupo').agg(
        habitantes = ('ojos_ibad', 'size'), prop_ojos_ibad = ('ojos_ibad', 'mean'),
        especia_media = ('especia_mg_dia', 'mean'),
        truncados = ('melange_sangre', lambda s: int((s == 0).sum())))
    print(resumen.round(3).to_string())
    print()
    print(pd.DataFrame({'Valor': [len(df), round(df['ojos_ibad'].mean(), 4), int((df['melange_sangre'] == 0).sum())]},
                       index = ['Habitantes', 'Proporción ojos Ibad', 'melange truncada en 0']).to_string())
