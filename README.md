# Regresión Lineal y Logística

Presentación hecha con [Slidev](https://sli.dev). La presentación está en la carpeta `slidev/`.

## Requisitos

- [Node.js](https://nodejs.org) 22 o superior
- [pnpm](https://pnpm.io) (`npm install -g pnpm`)

## Correr la presentación

```bash
cd slidev
pnpm install
pnpm dev
```

Se abre en el navegador en <http://localhost:3030>. Las flechas del teclado cambian de diapositiva y la tecla `o` muestra todas las diapositivas.

## Generar una versión estática

```bash
cd slidev
pnpm build
```

El resultado queda en `slidev/dist/` y se puede abrir con cualquier servidor estático, por ejemplo:

```bash
npx serve slidev/dist
```

## Exportar a PDF

```bash
cd slidev
npx playwright install chromium   # solo la primera vez
pnpm export
```

Genera `slidev/slides-export.pdf`.

## Correr las demos

Las demos ajustan los modelos sobre `datos/censo_arrakis.csv`. Todos los comandos se corren desde la raíz del repositorio.

### Python

Requiere Python 3. Instala las dependencias (de preferencia en un entorno virtual):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Corre la demo, que compara las implementaciones propias (`reg_lin.py`, `reg_log.py`) con scikit-learn:

```bash
python demo/python/demo_python.py
```

La salida esperada está en `demo/python/salida_python.txt`.

### R

Requiere [R](https://www.r-project.org) 4 o superior; solo usa paquetes base.

```bash
Rscript demo/r/reg_lin.R
Rscript demo/r/reg_log.R
```

Las salidas esperadas están en `demo/r/salida_reg_lin.txt` y `demo/r/salida_reg_log.txt`.