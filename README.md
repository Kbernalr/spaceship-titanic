# Spaceship Titanic — Machine Learning Challenge

Proyecto académico grupal de la asignatura Machine Learning de la Universidad Europea. El objetivo es predecir si un pasajero de la nave espacial fue transportado a otra dimensión (`Transported`), mediante modelos de clasificación binaria. Se utiliza CRISP-DM como guía metodológica.

**Fuente de datos:** [Spaceship Titanic — Kaggle](https://www.kaggle.com/competitions/spaceship-titanic).

## 1. Estructura del proyecto

```text
spaceship-titanic/
├── .github/
│   └── workflows/
│       └── generar_pdf.yml
├── data/
│   ├── raw/                       # CSV originales de Kaggle
│   │   ├── train.csv
│   │   ├── test.csv
│   │   └── sample_submission.csv
│   └── processed/                 # Datos generados por el preprocesamiento
├── notebooks/
│   ├── 01_eda.ipynb
│   ├── 02_preprocesamiento.ipynb
│   ├── 03_modelos_baseline.ipynb
│   ├── 04_modelos_optimizados.ipynb
│   └── 05_evaluacion_final.ipynb
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── data_loader.py
│   ├── preprocessing.py
│   └── utils.py
├── results/
│   ├── figures/
│   ├── metrics/
│   └── predictions/
├── docs/                          # Seccion del informe técnico
├── .gitignore
├── .python-version
├── pyproject.toml
├── uv.lock
├── requirements.txt
└── README.md
```

Los archivos CSV se encuentran en `data/raw/`, por lo que no se requiere una descarga manual ni crear carpetas de datos para ejecutar el proyecto. `data/processed/` se destina a los resultados del preprocesamiento. El entorno `.venv/` se crea localmente y no se versiona.

## 2. Requisitos y descarga del repositorio

- Git (si se utiliza la opción de clonar).
- Python 3.12 recomendado; comprobar la versión definida en `.python-version` y los requisitos de `pyproject.toml`.
- `uv` (opcional; también se puede trabajar con `pip`).
- Jupyter Notebook, JupyterLab o VS Code con las extensiones Python y Jupyter.

Desde una terminal:

```bash
git clone https://github.com/Kbernalr/spaceship-titanic.git
cd spaceship-titanic
```

También se puede descargar el código desde GitHub con **Code → Download ZIP**, descomprimirlo y abrir la carpeta raíz en una terminal. Si el repositorio aún es privado, se requieren permisos de acceso.

## 3. Instalación con uv (recomendada)

`uv` gestiona el entorno virtual y las dependencias del proyecto. El archivo `uv.lock` permite reproducir las versiones resueltas.

### 3.1. Instalar uv

**Windows (PowerShell):**

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**macOS/Linux:**

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Cerrar y volver a abrir la terminal si `uv` no se reconoce. Verificar la instalación:

```bash
uv --version
```

Consultar otras opciones en la [documentación oficial de uv](https://docs.astral.sh/uv/getting-started/installation/).

### 3.2. Instalar las dependencias

Desde la raíz del repositorio:

```bash
uv sync --locked
uv run --locked python --version
```

`uv sync --locked` crea `.venv/` e instala las dependencias del archivo de bloqueo, incluidas las de desarrollo predeterminadas. Si falta el intérprete, uv puede descargarlo automáticamente; también se puede ejecutar `uv python install 3.12` si esa es la versión definida por el equipo.

No ejecutar `uv init` ni volver a generar `uv.lock` para instalar un proyecto que ya está configurado.

### 3.3. Ejecutar Jupyter

```bash
uv run --locked jupyter notebook
```

Abrir `notebooks/01_eda.ipynb` en el navegador y ejecutar las celdas en orden. Si se utiliza VS Code, abrir la carpeta del proyecto, seleccionar el kernel del entorno `.venv` y ejecutar el notebook mediante **Run All**.

## 4. Instalación sin uv (Python y pip)

Esta opción utiliza `requirements.txt`, por lo que no es obligatorio instalar uv. Instalar previamente [Python](https://www.python.org/downloads/) en la versión indicada por el proyecto.

### Windows (PowerShell)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m jupyter notebook
```

Estos comandos no requieren activar el entorno virtual. Si se prefiere activarlo:

```powershell
.\.venv\Scripts\Activate.ps1
python -m jupyter notebook
```

### macOS/Linux

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m jupyter notebook
```

Si Jupyter o ipykernel no estuvieran incluidos en el archivo de dependencias, instalar `python -m pip install jupyter ipykernel` con el entorno correspondiente y notificarlo al equipo para actualizar los archivos de dependencias.

## 5. Ejecución desde VS Code

1. Abrir la carpeta raíz `spaceship-titanic`.
2. Instalar las extensiones Python y Jupyter si no están disponibles.
3. Abrir el notebook correspondiente y seleccionar **Select Kernel → Python Environments**.
4. Seleccionar `.venv/Scripts/python.exe` en Windows o `.venv/bin/python` en macOS/Linux.
5. Ejecutar las celdas de arriba hacia abajo con **Run All**.

## 6. Validación de la instalación y los datos

Desde la raíz del repositorio, verificar la lectura de los CSV mediante el módulo compartido:

**Con uv:**

```bash
uv run --locked python -c "from src.data_loader import load_data; print([df.shape for df in load_data()])"
```

**Sin uv (entorno activado):**

```bash
python -c "from src.data_loader import load_data; print([df.shape for df in load_data()])"
```

Resultado esperado:

```text
[(8693, 14), (4277, 13), (4277, 2)]
```

Si aparece `FileNotFoundError`, comprobar que el repositorio se haya clonado o extraído completamente y que los tres CSV se encuentren en `data/raw/`.

## 7. Orden de ejecución de los notebooks

| Orden | Notebook | Alcance |
|---|---|---|
| 1 | `01_eda.ipynb` | Comprensión del problema, calidad, estadística, visualizaciones e hipótesis |
| 2 | `02_preprocesamiento.ipynb` | Limpieza, imputación, transformaciones e ingeniería de variables |
| 3 | `03_modelos_baseline.ipynb` | Entrenamiento y evaluación de modelos base |
| 4 | `04_modelos_optimizados.ipynb` | Modelos avanzados y ajuste de hiperparámetros |
| 5 | `05_evaluacion_final.ipynb` | Comparación, evaluación final y predicciones |


## 8. Informe técnico

El informe se construye colaborativamente en Markdown
y se convierte automáticamente a PDF mediante
GitHub Actions.

- [Visualizar informe PDF](docs/informe.pdf)
- [Descargar informe PDF](https://raw.githubusercontent.com/Kbernalr/spaceship-titanic/main/docs/informe.pdf)
- [Consultar informe Markdown](docs/informe.md)

## 8. Referencias

- Kaggle. (2022). [Spaceship Titanic](https://www.kaggle.com/competitions/spaceship-titanic).
- Astral. [Documentación de uv](https://docs.astral.sh/uv/).