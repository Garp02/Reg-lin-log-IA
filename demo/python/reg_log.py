'''Regresión logística propia: descenso de gradiente e IRLS (Newton) sobre la log-loss, sin regularización.'''
import numpy as np
import pandas as pd

from reg_lin import RegresionLinealMultiple


class RegresionLogistica(RegresionLinealMultiple):

    def __init__(self, lr: float = 0.5, tol: float = 1e-6, max_iter: int = 100_000) -> None:

        super().__init__()
        self.lr = lr
        self.tol = tol
        self.max_iter = max_iter
        self.n_iter: int | None = None
        # Por iteración: log-loss y norma del gradiente (escala estandarizada)
        self.historial: dict[str, list[float]] = {'log_loss': [], 'norma_gradiente': []}

    @staticmethod
    def sigmoide(z: np.ndarray) -> np.ndarray:

        return 1 / (1 + np.exp(-z))

    @staticmethod
    def log_loss(y: np.ndarray, p: np.ndarray, eps: float = 1e-15) -> float:

        p = np.clip(p, eps, 1 - eps)

        return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))

    def _paso(self, Z: np.ndarray, y: np.ndarray, g: np.ndarray, p: np.ndarray,
              gradiente: np.ndarray) -> np.ndarray:

        # Descenso de gradiente: g <- g - lr * gradiente
        return g - self.lr * gradiente

    def fit(self, X: np.ndarray | pd.DataFrame, y: np.ndarray) -> None:

        if isinstance(X, pd.DataFrame):
            self.nombres = ['Intercepto'] + list(X.columns)
        X = np.asarray(X, dtype = float)
        y = np.asarray(y, dtype = float)

        # Estandarizar: escalas parecidas permiten una sola tasa de aprendizaje
        media = X.mean(axis = 0)
        desviacion = X.std(axis = 0)
        Z_aumentada = self._matriz_diseno((X - media) / desviacion)

        g = np.zeros(Z_aumentada.shape[1])
        self.historial = {'log_loss': [], 'norma_gradiente': []}
        # n_iter cuenta actualizaciones de g (pasos), igual que glm y sklearn
        self.n_iter = 0
        while True:
            p = self.sigmoide(Z_aumentada @ g)
            # Gradiente de la log-loss: Z^T (sigma(Zg) - y) / n
            gradiente = Z_aumentada.T @ (p - y) / len(y)
            norma = float(np.linalg.norm(gradiente))
            self.historial['log_loss'].append(self.log_loss(y, p))
            self.historial['norma_gradiente'].append(norma)
            if norma < self.tol or self.n_iter == self.max_iter:
                break
            g = self._paso(Z_aumentada, y, g, p, gradiente)
            self.n_iter += 1

        # Regresar a la escala original: b_j = g_j / s_j,  b_0 = g_0 - Sigma g_j m_j / s_j
        b_pendientes = g[1:] / desviacion
        self.b = np.concatenate(([g[0] - np.sum(b_pendientes * media)], b_pendientes))

    def predict_proba(self, X: np.ndarray | pd.DataFrame) -> np.ndarray:

        # El predictor lineal es el de la clase padre; la sigmoide lo lleva a (0, 1)
        return self.sigmoide(super().predict(X))

    def predict(self, X: np.ndarray | pd.DataFrame, umbral: float = 0.5) -> np.ndarray:

        return (self.predict_proba(X) >= umbral).astype(int)


class RegresionLogisticaIRLS(RegresionLogistica):

    def __init__(self, tol: float = 1e-7, max_iter: int = 100) -> None:

        super().__init__(tol = tol, max_iter = max_iter)

    def _paso(self, Z: np.ndarray, y: np.ndarray, g: np.ndarray, p: np.ndarray,
              gradiente: np.ndarray) -> np.ndarray:

        # Newton: H = Z^T W Z / n con W = diag(p (1 - p)); g <- g - H^{-1} gradiente
        w = p * (1 - p)
        hessiana = (Z * w[:, None]).T @ Z / len(y)

        return g - np.linalg.solve(hessiana, gradiente)
