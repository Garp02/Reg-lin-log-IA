# Regresión logística: implementación propia (descenso de gradiente) y validación con glm().
# Ejecutar desde la raíz del proyecto:  Rscript demo/r/reg_log.R
options(width = 120)

leer_censo <- function(ruta = 'datos/censo_arrakis.csv') {
  censo <- read.csv(ruta, encoding = 'UTF-8')
  # faccion y subfaccion juntas son colineales: se combinan en una sola categórica
  grupo <- ifelse(censo$subfaccion == 'Ninguna', censo$faccion,
                  paste(censo$faccion, censo$subfaccion, sep = '-'))
  # Mismas categorías de referencia que en Python
  censo$grupo         <- relevel(factor(grupo), ref = 'Fremen')
  censo$planeta_natal <- relevel(factor(censo$planeta_natal), ref = 'Arrakis')
  censo$ocupacion     <- relevel(factor(censo$ocupacion), ref = 'Comerciante')
  censo$destiltraje   <- relevel(factor(censo$destiltraje), ref = 'No')
  censo
}

titulo <- function(texto) cat('\n', strrep('=', 78), '\n', texto, '\n', strrep('=', 78), '\n', sep = '')

censo <- leer_censo()
formula_log <- ojos_ibad ~ edad + anios_arrakis + especia_mg_dia + agua_l_dia + horas_sol +
  grupo + planeta_natal + ocupacion + destiltraje

verdaderos <- c('(Intercept)' = -5.2, especia_mg_dia = 0.30, anios_arrakis = 0.12,
                'ocupacionTrabajador de especia' = 1.3, 'grupoBene Gesserit' = -1.2,
                'grupoCofradía-Navegante' = 1.0, 'grupoTleilaxu-Baila Caras' = 1.5)

# ------------------------------------------------------- implementación propia
sigmoide <- function(z) 1 / (1 + exp(-z))

reg_log_gd <- function(X, y, lr = 1, tol = 1e-7, max_iter = 1e5) {
  # X sin columna de unos; se estandariza para usar una sola tasa de aprendizaje
  media <- colMeans(X)
  desviacion <- sqrt(colMeans(sweep(X, 2, media)^2))
  Z <- cbind(1, sweep(sweep(X, 2, media), 2, desviacion, '/'))

  g <- rep(0, ncol(Z))
  # n_iter cuenta actualizaciones de g (pasos), igual que glm
  n_iter <- 0
  repeat {
    p <- sigmoide(Z %*% g)
    gradiente <- t(Z) %*% (p - y) / length(y)
    if (sqrt(sum(gradiente^2)) < tol || n_iter == max_iter) break
    g <- g - lr * gradiente
    n_iter <- n_iter + 1
  }

  # Regresar a la escala original
  pendientes <- g[-1] / desviacion
  b <- c(g[1] - sum(pendientes * media), pendientes)
  list(b = setNames(b, c('(Intercept)', colnames(X))), n_iter = n_iter)
}

X <- model.matrix(formula_log, data = censo)[, -1]
y <- censo$ojos_ibad
tiempo_gd <- system.time(propia <- reg_log_gd(X, y))[['elapsed']]

# ----------------------------------------------------------------- glm()
titulo('LOGÍSTICA | summary(glm)')
logistica <- glm(formula_log, data = censo,
                 family = binomial(link = 'logit'))
print(summary(logistica))

titulo('PROPIA (GD) vs glm vs VERDADEROS')
coefs <- summary(logistica)$coefficients
comparacion <- data.frame(
  verdadero = ifelse(names(propia$b) %in% names(verdaderos), verdaderos[names(propia$b)], 0),
  propia = propia$b,
  glm = coef(logistica),
  dif_abs = abs(propia$b - coef(logistica)),
  err_est = coefs[, 'Std. Error'],
  p_valor = coefs[, 'Pr(>|z|)']
)
ic <- confint.default(logistica)
comparacion$en_IC95 <- comparacion$verdadero >= ic[, 1] & comparacion$verdadero <= ic[, 2]
print(cbind(round(comparacion[, 1:6], 4), en_IC95 = comparacion$en_IC95))

print(data.frame(
  propia_gd = c(propia$n_iter, tiempo_gd * 1000),
  glm_irls = c(logistica$iter, NA),
  row.names = c('Iteraciones', 'Tiempo (ms)')
))
cat('\nMáxima diferencia propia vs glm:', format(max(comparacion$dif_abs), digits = 3), '\n')

titulo('ODDS RATIOS E IC 95 % (Wald)')
odds <- exp(cbind(OR = coef(logistica), confint.default(logistica)))
print(round(odds, 4))

titulo('AJUSTE GLOBAL')
nulo <- glm(ojos_ibad ~ 1, data = censo, family = binomial)
print(data.frame(
  valor = round(c(logistica$null.deviance, logistica$deviance, AIC(logistica), logistica$iter), 4),
  row.names = c('Devianza nula', 'Devianza residual', 'AIC', 'Iteraciones Fisher scoring')
))
print(anova(nulo, logistica, test = 'Chisq'))

# ------------------------------------------------------------------ métricas
titulo('MÉTRICAS | umbral 0.5, en la muestra de ajuste')
p <- fitted(logistica)
pred <- as.integer(p >= 0.5)
print(table(Real = y, Pred = pred))

vp <- sum(pred == 1 & y == 1)
# ROC-AUC por rangos (Mann-Whitney)
n1 <- sum(y == 1)
n0 <- sum(y == 0)
auc <- (sum(rank(p)[y == 1]) - n1 * (n1 + 1) / 2) / (n1 * n0)
# Precisión promedio: media de la precisión en cada positivo, ordenando por p
orden <- order(p, decreasing = TRUE)
ap <- mean((cumsum(y[orden]) / seq_along(orden))[y[orden] == 1])
print(data.frame(
  valor = round(c(mean(pred == y), 1 - mean(y), vp / sum(pred == 1), vp / n1, auc, ap), 4),
  row.names = c('Exactitud', 'Línea base', 'Precisión', 'Recall', 'ROC-AUC', 'Precisión promedio (AP)')
))

# ------------------------------------------------------- variable de confusión
titulo('CONFUSIÓN | grupo solo vs modelo completo (referencia: Fremen)')
solo_grupo <- glm(ojos_ibad ~ grupo, data = censo, family = binomial)
filas <- grep('^grupo', names(coef(logistica)), value = TRUE)
coefs_solo <- summary(solo_grupo)$coefficients
print(data.frame(
  solo_grupo = round(coefs_solo[filas, 'Estimate'], 4),
  p_solo = signif(coefs_solo[filas, 'Pr(>|z|)'], 3),
  completo = round(coefs[filas, 'Estimate'], 4),
  p_completo = signif(coefs[filas, 'Pr(>|z|)'], 3),
  verdadero = ifelse(filas %in% names(verdaderos), verdaderos[filas], 0)
))

# ------------------------------------------------- vista univariada (diapositivas)
titulo('VISTA UNIVARIADA | ojos_ibad ~ especia_mg_dia')
univariada <- glm(ojos_ibad ~ especia_mg_dia, data = censo, family = binomial)
uni_propia <- reg_log_gd(model.matrix(~ especia_mg_dia, censo)[, -1, drop = FALSE], y)
print(data.frame(propia = uni_propia$b, glm = coef(univariada)), digits = 6)
