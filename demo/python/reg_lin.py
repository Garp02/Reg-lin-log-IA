'''Regresión lineal propia: sumatorias (simple) y ecuación normal (múltiple).'''
import numpy as np
import pandas as pd


# Categoría de referencia de cada variable categórica (las mismas que en R)
REFERENCIAS = {
    'grupo': 'Fremen',
    'planeta_natal': 'Arrakis',
    'ocupacion': 'Comerciante',
    'destiltraje': 'No',
}


def agregar_grupo(df: pd.DataFrame) -> pd.DataFrame:

    # faccion y subfaccion juntas son colineales: se combinan en una sola categórica
    df = df.copy()
    df['grupo'] = df['faccion'].where(df['subfaccion'] == 'Ninguna',
                                      df['faccion'] + '-' + df['subfaccion'])

    return df.drop(columns = ['faccion', 'subfaccion'])


def codificar(df: pd.DataFrame, referencias: dict[str, str] = REFERENCIAS) -> pd.DataFrame:

    if 'grupo' in referencias and 'grupo' not in df:
        df = agregar_grupo(df)
    df = df.copy()
    for columna, referencia in referencias.items():
        # La referencia va primero para que drop_first la elimine
        otras = sorted(c for c in df[columna].unique() if c != referencia)
        df[columna] = pd.Categorical(df[columna], categories = [referencia] + otras)

    return pd.get_dummies(df, columns = list(referencias), drop_first = True, dtype = float)


class RegresionLinealSimple:

    def __init__(self) -> None:

        self.b0: float | None = None
        self.b1: float | None = None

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

    def predict(self, x: np.ndarray) -> np.ndarray:

        y_gorro = self.b0 + self.b1 * x

        return y_gorro

    def r2_score(self, x: np.ndarray, y: np.ndarray) -> float:

        y_gorro = self.predict(x)
        y_barra = np.mean(y)

        suma_explicada = np.sum((y_gorro - y_barra) ** 2)
        suma_total = np.sum((y - y_barra) ** 2)

        return float(suma_explicada / suma_total)


class RegresionLinealMultiple:

    def __init__(self) -> None:

        self.b: np.ndarray | None = None
        self.nombres: list[str] | None = None

    def _matriz_diseno(self, X: np.ndarray) -> np.ndarray:

        unos = np.ones((X.shape[0], 1))

        return np.hstack((unos, X))

    def fit(self, X: np.ndarray | pd.DataFrame, y: np.ndarray) -> None:

        if isinstance(X, pd.DataFrame):
            self.nombres = ['Intercepto'] + list(X.columns)
        X = np.asarray(X, dtype = float)
        y = np.asarray(y, dtype = float)

        # Ecuación normal X^T X b = X^T y, sin invertir X^T X
        X_aumentada = self._matriz_diseno(X)
        self.b = np.linalg.solve(X_aumentada.T @ X_aumentada, X_aumentada.T @ y)

    def predict(self, X: np.ndarray | pd.DataFrame) -> np.ndarray:

        X_aumentada = self._matriz_diseno(np.asarray(X, dtype = float))
        y_gorro = X_aumentada @ self.b

        return y_gorro

    def r2_score(self, X: np.ndarray | pd.DataFrame, y: np.ndarray) -> float:

        y_gorro = self.predict(X)
        y_barra = np.mean(y)

        # 1 - SS_res / SS_tot: válido también fuera de la muestra de entrenamiento
        suma_residual = np.sum((y - y_gorro) ** 2)
        suma_total = np.sum((y - y_barra) ** 2)

        return float(1 - suma_residual / suma_total)

    def coeficientes(self) -> pd.Series:

        return pd.Series(self.b, index = self.nombres)
