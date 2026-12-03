<p align="center">
  <img src="assets/banner.png" alt="RACM — Análisis Epidemiológico: Microdatos ENSANUT México" width="100%" />
</p>

# 📊 Análisis Epidemiológico Poblacional: Consumo de Azúcar y Obesidad en México (Microdatos ENSANUT)

[![Python Version](https://img.shields.io/badge/Python-3.10%2B-blue.svg?logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](file:///g:/Mi%20unidad/Drive.alumno.udg.mx/Proyectos/Analisis-Epidemiologico-ENSANUT/LICENSE)
[![Pandas](https://img.shields.io/badge/Data-Pandas%20%7C%20NumPy-150458.svg?logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![Data Source: ENSANUT](https://img.shields.io/badge/Data%20Source-ENSANUT%20INSP-green.svg)](https://ensanut.insp.mx/)
[![Status](https://img.shields.io/badge/Status-Completed-success.svg)](#)

Estudio observacional y pipeline de ingeniería de datos aplicado a los microdatos oficiales de la **Encuesta Nacional de Salud y Nutrición (ENSANUT)** de México. El proyecto analiza la correlación estructural entre la frecuencia semanal de consumo de bebidas azucaradas y la prevalencia de obesidad clínica ($\text{IMC} \ge 30.0\text{ kg/m}^2$) a escala geográfica (32 entidades) y sociodemográfica (4 estratos urbanos).

---

## 📌 Tabla de Contenidos

1. [Descripción del Proyecto](#-descripción-del-proyecto)
2. [Estructura del Repositorio](#-estructura-del-repositorio)
3. [Arquitectura del Pipeline de Datos (ETL)](#-arquitectura-del-pipeline-de-datos-etl)
4. [Principales Hallazgos Epidemiológicos](#-principales-hallazgos-epidemiológicos)
5. [Galería de Visualizaciones](#-galería-de-visualizaciones)
6. [Instalación y Guía de Uso](#-instalación-y-guía-de-uso)
7. [Tecnologías Utilizadas](#-tecnologías-utilizadas)
8. [Documentación Técnica Detallada](#-documentación-técnica-detallada)
9. [Autor y Afiliación](#-autor-y-afiliación)
10. [Licencia](#-licencia)

---

## 🔬 Descripción del Proyecto

México enfrenta una de las mayores crisis de salud pública por enfermedades crónicas no transmisibles a nivel global. Sin embargo, los análisis tradicionales suelen limitarse a comparaciones univariadas simples. 

Este estudio procesa bases de datos complejas gubernamentales con un enfoque de **salud pública basada en evidencia**, respondiendo a dos interrogantes clave:
1. ¿Existe una correlación lineal positiva detectable entre el consumo promedio de refresco azucarado y la prevalencia de obesidad entre entidades federativas?
2. ¿Cómo varía la prevalencia de obesidad y el consumo dietético en función del grado de urbanización (rural vs. metropolitano)?

---

## 📂 Estructura del Repositorio

```text
Analisis-Epidemiologico-ENSANUT/
├── .editorconfig                # Configuración de espaciado y codificación
├── .gitattributes               # Tratamiento de saltos de línea y artefactos
├── .gitignore                   # Exclusión de datos pesados, venv e IDEs
├── DOCUMENTACION_TECNICA.md     # Documentación técnica y metodológica completa
├── LICENSE                      # Licencia MIT de código abierto
├── README.md                    # Descripción general y reporte ejecutivo
├── requirements.txt             # Librerías de Python requeridas
├── run_pipeline.py              # Script orquestador para ejecución integral
├── datos/
│   ├── README.md                # Diccionario e instrucciones de las fuentes ENSANUT
│   ├── alimentos.csv            # Frecuencia de consumo alimentario (ignorado en git)
│   ├── antropometria.csv        # Somatometría e IMC (ignorado en git)
│   ├── hemoglobina.csv          # Niveles de hemoglobina HemoCue (ignorado en git)
│   ├── tabla_maestra.csv        # Tabla consolidada relacional (ignorado en git)
│   └── tabla_limpia.csv         # Datos limpios con filtros biológicos OMS (ignorado en git)
├── results/
│   ├── barras_estrato_obesidad.png       # Prevalencia por nivel de urbanización
│   ├── barras_top_obesidad.png           # Top 10 entidades con mayor tasa de obesidad
│   └── dispersion_refresco_obesidad.png  # Gráfico de regresión refresco vs obesidad
└── scripts/
    ├── 1_carga_y_fusion.py      # Fase 1: Extracción, pivoteo y cruce por Folio
    ├── 2_limpieza_datos.py      # Fase 2: Coerción numérica y filtros biológicos OMS
    └── 3_analisis_poblacional.py # Fase 3: Inferencia poblacional y visualización
```

---

## 🏗️ Arquitectura del Pipeline de Datos (ETL)

El procesamiento de datos se organiza en tres fases secuenciales y reproducibles:

```mermaid
flowchart LR
    A["datos/*.csv\n(Crudos ENSANUT)"] --> B["1_carga_y_fusion.py\n(Join relacional & Pivot)"]
    B --> C["tabla_maestra.csv\n(Consolidado crudo)"]
    C --> D["2_limpieza_datos.py\n(Filtros OMS 18-100 años)"]
    D --> E["tabla_limpia.csv\n(Dataset analítico)"]
    E --> F["3_analisis_poblacional.py\n(Agregación & Estadísticas)"]
    F --> G["results/*.png\n(Figuras 300 DPI)"]
```

1. **[`scripts/1_carga_y_fusion.py`](file:///g:/Mi%20unidad/Drive.alumno.udg.mx/Proyectos/Analisis-Epidemiologico-ENSANUT/scripts/1_carga_y_fusion.py)**:
   - Resuelve el desbalance estructural entre tablas antropométricas, hematológicas y cuestionarios dietéticos.
   - Aplica una tabla dinámica (`pivot_table`) sobre el cuestionario de alimentos para transformar variables longitudinales a formato tabular por individuo.
   - Fusiona las tres fuentes mediante `Inner Join` con la llave unívoca `Folio_Paciente`.

2. **[`scripts/2_limpieza_datos.py`](file:///g:/Mi%20unidad/Drive.alumno.udg.mx/Proyectos/Analisis-Epidemiologico-ENSANUT/scripts/2_limpieza_datos.py)**:
   - Normaliza separadores decimales (`coma` a `punto`) y fuerza coerción a tipos numéricos de punto flotante.
   - Aplica filtros de **plausibilidad biológica de la Organización Mundial de la Salud (OMS)** para cohortes adultas (18 a 100 años):
     - Peso: $30.0 \le \text{kg} \le 300.0$
     - Talla: $100.0 \le \text{cm} \le 250.0$
     - Hemoglobina: $5.0 \le \text{g/dL} \le 25.0$
   - Imputa con $0$ las respuestas dietéticas no registradas.

3. **[`scripts/3_analisis_poblacional.py`](file:///g:/Mi%20unidad/Drive.alumno.udg.mx/Proyectos/Analisis-Epidemiologico-ENSANUT/scripts/3_analisis_poblacional.py)**:
   - Decodifica los códigos del INEGI para las 32 entidades y los 4 estratos sociourbanos.
   - Aplica un filtro de rigor muestral ($N \ge 10$ por estado) para aislar la señal poblacional de artefactos de muestreo.
   - Calcula coeficientes de correlación de Pearson y exporta gráficos en alta resolución a `results/`.

---

## 📈 Principales Hallazgos Epidemiológicos

### 1. Correlación de Pearson ($r = 0.182$)
Se detectó una **correlación lineal positiva moderada** a nivel estatal entre los días de consumo semanal de refresco regular y la prevalencia de obesidad:
- Entidades del norte del país como **Tamaulipas** y **Nuevo León** forman un conglomerado crítico de alta exposición ($>4$ días de refresco por semana) y alta prevalencia de obesidad ($>53\%$).

### 2. La Paradoja de la Transición Nutricional por Estrato
Al contrastar la prevalencia con el grado de urbanización surge un patrón epidemiológico crucial:

| Estrato Sociourbano | Población ($N$) | Promedio Días Refresco | Prevalencia de Obesidad |
| :--- | :---: | :---: | :---: |
| **Rural (`<2.5k habs`)** | 111 | 2.57 días | **49.55%** |
| **Metropolitano (`>100k habs`)** | 200 | 2.80 días | **49.00%** |
| **Urbano Bajo (`2.5k-15k habs`)** | 77 | 3.35 días | **48.05%** |
| **Urbano Medio (`15k-100k habs`)** | 95 | **3.38 días** | **46.32%** |

- **Conclusión de Salud Pública:** Las comunidades rurales presentan la **tasa de obesidad más alta del país (49.55%)**, a pesar de consumir **menos días de refresco (2.57)** que las zonas urbanas medianas (3.38 días). Esto confirma que en las zonas rurales intervienen determinantes estructurales adicionales, como la sustitución calórica por alimentos ultraprocesados de bajo costo, harinas refinadas y menor acceso a alimentos frescos o actividad física programada.

---

## 🖼️ Galería de Visualizaciones

Las figuras generadas en resolución de `300 DPI` se almacenan en el directorio [`results/`](file:///g:/Mi%20unidad/Drive.alumno.udg.mx/Proyectos/Analisis-Epidemiologico-ENSANUT/results):

- **Dispersión Estatal (Consumo de Refresco vs. Prevalencia de Obesidad):**  
  [Ver gráfica de dispersión](file:///g:/Mi%20unidad/Drive.alumno.udg.mx/Proyectos/Analisis-Epidemiologico-ENSANUT/results/dispersion_refresco_obesidad.png)
- **Top 10 Entidades Federativas con Mayor Prevalencia de Obesidad:**  
  [Ver gráfica de barras por estado](file:///g:/Mi%20unidad/Drive.alumno.udg.mx/Proyectos/Analisis-Epidemiologico-ENSANUT/results/barras_top_obesidad.png)
- **Prevalencia de Obesidad según Entorno Sociourbano:**  
  [Ver gráfica de estratos](file:///g:/Mi%20unidad/Drive.alumno.udg.mx/Proyectos/Analisis-Epidemiologico-ENSANUT/results/barras_estrato_obesidad.png)

---

## 🚀 Instalación y Guía de Uso

### 1. Clonar el repositorio y acceder a él
```bash
git clone https://github.com/robertochagra/Analisis-Epidemiologico-ENSANUT.git
cd Analisis-Epidemiologico-ENSANUT
```

### 2. Configurar el Entorno Virtual
```bash
python -m venv .venv

# Activar en Windows (PowerShell):
.venv\Scripts\Activate.ps1

# Activar en Linux/macOS:
# source .venv/bin/activate
```

### 3. Instalar Dependencias
```bash
pip install -r requirements.txt
```

### 4. Ejecutar el Pipeline

**Opción A: Ejecutar todo de inicio a fin con el orquestador (Recomendado)**
```bash
python run_pipeline.py
```

**Opción B: Ejecutar fase por fase de forma individual**
```bash
python scripts/1_carga_y_fusion.py
python scripts/2_limpieza_datos.py
python scripts/3_analisis_poblacional.py
```

---

## 🛠️ Tecnologías Utilizadas

- **Lenguaje:** [Python 3.10+](https://www.python.org/)
- **Manipulación e Ingeniería de Datos:** [`pandas`](https://pandas.pydata.org/), [`numpy`](https://numpy.org/)
- **Visualización Científica:** [`matplotlib`](https://matplotlib.org/), [`seaborn`](https://seaborn.pydata.org/)
- **Gestión de Entornos y Rutas Dinámicas:** `pathlib`, `subprocess`, `sys`

---

## 📘 Documentación Técnica Detallada

Para una revisión completa de los diccionarios de variables, fórmulas matemáticas, justificaciones fisiológicas de la OMS y consideraciones metodológicas, consulta el archivo:
- [**`DOCUMENTACION_TECNICA.md`**](file:///g:/Mi%20unidad/Drive.alumno.udg.mx/Proyectos/Analisis-Epidemiologico-ENSANUT/DOCUMENTACION_TECNICA.md)

---

## 👨‍💻 Autor y Afiliación

**Roberto Alejandro Chagra Martínez**  
- *Licenciatura en Nutrición*  
- *Estudiante de la Licenciatura en Inteligencia Artificial y Ciencia de Datos*  
- **Institución:** Universidad de Guadalajara (UdeG), Jalisco, México.  
- **Email:** `roberto.chagra4712@alumnos.udg.mx`

---

## 📄 Licencia

Este proyecto se distribuye bajo la licencia **MIT**. Para más detalles, consulta el archivo [LICENSE](file:///g:/Mi%20unidad/Drive.alumno.udg.mx/Proyectos/Analisis-Epidemiologico-ENSANUT/LICENSE).
