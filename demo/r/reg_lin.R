# Regresión lineal: implementación propia (ecuación normal) y validación con lm().
# Ejecutar desde la raíz del proyecto:  Rscript demo/r/reg_lin.R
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
formula_lin <- melange_sangre ~ edad + anios_arrakis + especia_mg_dia + agua_l_dia + horas_sol +
  grupo + planeta_natal + ocupacion + destiltraje

# Coeficientes con los que se generaron los datos; el resto vale 0
verdaderos <- c('(Intercept)' = 8, especia_mg_dia = 3.2, anios_arrakis = 0.45, horas_sol = 0.8,
                agua_l_dia = -1.5, edad = 0.05, 'grupoBene Gesserit' = -8,
                'grupoCofradía-Agente' = 6, 'grupoCofradía-Navegante' = 15,
                'grupoTleilaxu-Ghola' = 5, 'grupoTleilaxu-Baila Caras' = -4)

# ------------------------------------------------------- implementación propia
reg_lin_matricial <- function(X, y) {
  # Ecuación normal X^T X b = X^T y, sin invertir X^T X
  b <- solve(t(X) %*% X, t(X) %*% y)
  setNames(as.vector(b), colnames(X))
}

X <- model.matrix(formula_lin, data = censo)
y <- censo$melange_sangre
b_propia <- reg_lin_matricial(X, y)

# ------------------------------------------------- rango completo: faccion + subfaccion
titulo('RANGO COMPLETO | faccion + subfaccion frente a grupo')
censo$faccion    <- relevel(factor(censo$faccion), ref = 'Fremen')
censo$subfaccion <- relevel(factor(censo$subfaccion), ref = 'Ninguna')
colineal <- lm(melange_sangre ~ edad + anios_arrakis + especia_mg_dia + agua_l_dia + horas_sol +
                 faccion + subfaccion + planeta_natal + ocupacion + destiltraje, data = censo)
X_colineal <- model.matrix(colineal)
print(data.frame(
  columnas = c(ncol(X_colineal), ncol(X)),
  rango = c(qr(X_colineal)$rank, qr(X)$rank),
  row.names = c('faccion + subfaccion', 'grupo')
))
cat('\nCoeficientes que lm no puede estimar (NA):\n')
print(coef(colineal)[is.na(coef(colineal))])
cat('\nalias(): cada columna sobrante es combinación exacta de otras\n')
dependencias <- alias(colineal)$Complete
print(dependencias[, colSums(dependencias != 0) > 0])

# ------------------------------------------------------------------ lm()
titulo('LINEAL UNIVARIADA | melange_sangre ~ especia_mg_dia')
simple <- lm(melange_sangre ~ especia_mg_dia, data = censo)
print(data.frame(
  propia = reg_lin_matricial(model.matrix(~ especia_mg_dia, censo), y),
  lm = coef(simple),
  row.names = c('b0', 'b1')
), digits = 6)
cat('R2:', round(summary(simple)$r.squared, 4), '\n')

titulo('LINEAL MÚLTIPLE | summary(lm)')
lineal <- lm(formula_lin, data = censo)
print(summary(lineal))

titulo('PROPIA vs lm vs VERDADEROS')
comparacion <- data.frame(
  verdadero = ifelse(names(b_propia) %in% names(verdaderos), verdaderos[names(b_propia)], 0),
  propia = b_propia,
  lm = coef(lineal),
  dif_abs = abs(b_propia - coef(lineal)),
  err_est = summary(lineal)$coefficients[, 'Std. Error'],
  p_valor = summary(lineal)$coefficients[, 'Pr(>|t|)']
)
ic <- confint(lineal)
comparacion$en_IC95 <- comparacion$verdadero >= ic[, 1] & comparacion$verdadero <= ic[, 2]
print(cbind(round(comparacion[, 1:6], 4), en_IC95 = comparacion$en_IC95))
cat('\nMáxima diferencia propia vs lm:', format(max(comparacion$dif_abs), digits = 3), '\n')

titulo('AJUSTE GLOBAL')
resumen <- summary(lineal)
print(data.frame(
  valor = round(c(resumen$r.squared, resumen$adj.r.squared, resumen$sigma,
                  resumen$fstatistic[['value']], AIC(lineal)), 4),
  row.names = c('R2', 'R2 ajustado', 'Error estándar residual', 'F', 'AIC')
))

cat('\nIntervalos de confianza al 95 % (variables con efecto verdadero)\n')
print(round(confint(lineal)[names(verdaderos), ], 4))

# ¿Aportan algo planeta_natal, ocupacion y destiltraje? Prueba F anidada
titulo('PRUEBA F | ¿sobran planeta_natal, ocupacion y destiltraje?')
reducido <- lm(melange_sangre ~ edad + anios_arrakis + especia_mg_dia + agua_l_dia + horas_sol + grupo,
               data = censo)
print(anova(reducido, lineal))

# Diagnóstico: residuos vs ajustados, Q-Q, escala-ubicación, palanca
png('demo/r/diagnostico_residuos.png', width = 1200, height = 1000, res = 150)
par(mfrow = c(2, 2))
plot(lineal)
invisible(dev.off())
