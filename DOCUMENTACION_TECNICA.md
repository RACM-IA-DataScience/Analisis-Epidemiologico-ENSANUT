# 📘 Documentación Técnica — Análisis Epidemiológico Poblacional ENSANUT

**Autor:** Roberto Alejandro Chagra Martínez  
**Institución:** Universidad de Guadalajara (UdeG)  
**Tecnologías:** Python 3, `pandas`, `numpy`, `matplotlib`, `seaborn`  
**Tipo:** Pipeline ETL e Investigación Observacional en Salud Pública y Epidemiología Nutricional  

---

## 1. Resumen Ejecutivo

Este proyecto implementa un **pipeline reproducible de Ingeniería y Ciencia de Datos (ETL + Análisis Estadístico)** sobre los microdatos oficiales de la **Encuesta Nacional de Salud y Nutrición (ENSANUT)** de México. Su propósito primordial es evaluar cuantitativamente la asociación ecológica y demográfica entre la frecuencia de consumo de bebidas azucaradas y la prevalencia de obesidad clínica ($\text{IMC} \ge 30.0\text{ kg/m}^2$) a través de las 32 entidades federativas y los 4 estratos sociourbanos del país.

```mermaid
flowchart TD
    subgraph Extracción["Fase 1: Extracción y Fusión (1_carga_y_fusion.py)"]
        A1[("antropometria.csv\n(sep=';', dec=',')")] --> M["Inner Join por Folio_Paciente"]
        A2[("hemoglobina.csv\n(sep=';', dec=',')")] --> M
        A3[("alimentos.csv\n(sep=';', dec=',')")] --> P["Pivot Table (filtro refresco/carne, pa1)"] --> M
        M --> TM[("tabla_maestra.csv")]
    end

    subgraph Transformación["Fase 2: Limpieza y Rigor OMS (2_limpieza_datos.py)"]
        TM --> C1["Normalización Decimal (, -> .) y Coerción Numérica"]
        C1 --> C2["Imputación de Cero Días a Respuestas Nulas de Dieta"]
        C2 --> C3["Eliminación de Nulos en Variables Clínicas"]
        C3 --> C4["Filtros de Plausibilidad Biológica OMS (Adultos 18-100)"]
        C4 --> TL[("tabla_limpia.csv")]
    end

    subgraph Análisis["Fase 3: Modelado Poblacional (3_analisis_poblacional.py)"]
        TL --> G1["Mapeo de Catálogos (32 Estados INEGI y 4 Estratos)"]
        G1 --> G2["Filtro de Rigor Muestral (N >= 10 por Estado)"]
        G2 --> G3["Cálculo de Prevalencia y Correlación de Pearson"]
        G3 --> V1["Exportación de Figuras Científicas a 300 DPI (results/)"]
    end
```

---

## 2. Estructura del Repositorio

```text
Analisis-Epidemiologico-ENSANUT/
├── .editorconfig                # Estandarización de estilo entre editores
├── .gitattributes               # Control de fin de línea y tratamiento de binarios
├── .gitignore                   # Exclusión de entornos, cachés y bases de datos CSV masivas
├── DOCUMENTACION_TECNICA.md     # Especificación exhaustiva de arquitectura, ETL y estadística
├── LICENSE                      # Licencia MIT (código abierto)
├── README.md                    # Presentación ejecutiva del estudio y guía rápida
├── requirements.txt             # Dependencias exactas del ecosistema analítico
├── run_pipeline.py              # Orquestador integral del pipeline (ejecución 1-click)
├── datos/
│   ├── README.md                # Guía de fuentes y diccionario de archivos de datos
│   ├── alimentos.csv            # Microdatos crudos de frecuencia alimentaria (ignorado en git)
│   ├── antropometria.csv        # Microdatos crudos de somatometría (ignorado en git)
│   ├── hemoglobina.csv          # Microdatos crudos de HemoCue (ignorado en git)
│   ├── tabla_maestra.csv        # Consolidado relacional intermedio (ignorado en git)
│   └── tabla_limpia.csv         # Cohorte depurada y filtrada (ignorado en git)
├── results/
│   ├── barras_estrato_obesidad.png       # Gráfica: Prevalencia por estrato sociourbano
│   ├── barras_top_obesidad.png           # Gráfica: Top 10 estados con mayor obesidad
│   └── dispersion_refresco_obesidad.png  # Gráfica: Regresión refresco vs prevalencia
└── scripts/
    ├── 1_carga_y_fusion.py      # Fase 1: Ingesta, pivoteo y cruce relacional
    ├── 2_limpieza_datos.py      # Fase 2: Saneamiento, coerción y filtros OMS
    └── 3_analisis_poblacional.py # Fase 3: Agregación, estadística y visualización
```

---

## 3. Especificación Técnica de las 3 Fases del Pipeline

### 3.1 Fase 1: Ingesta, Pivoteo y Cruce Relacional ([`scripts/1_carga_y_fusion.py`](file:///g:/Mi%20unidad/Drive.alumno.udg.mx/Proyectos/Analisis-Epidemiologico-ENSANUT/scripts/1_carga_y_fusion.py))

Los archivos crudos de ENSANUT están formateados con delimitador de punto y coma (`sep=';'`) y coma para valores decimales (`decimal=','`). El script normaliza de manera dinámica las rutas empleando `Path(__file__).resolve().parent.parent` e integra tres tablas independientes:

1. **Antropometría (`antropometria.csv`)**:
   - Lee mediciones de talla, peso e IMC.
   - Renombra variables crudas a nombres clínicos estandarizados:
     - `FOLIO_INT` $\rightarrow$ `Folio_Paciente`
     - `entidad` $\rightarrow$ `Estado_Rep`
     - `upm` $\rightarrow$ `UPM_Zona`
     - `an01_1` $\rightarrow$ `Peso_Kg`
     - `an04_1` $\rightarrow$ `Talla_Cm`
     - `imc` $\rightarrow$ `IMC_Calculado`
     - `h0303` $\rightarrow$ `edad`
     - `h0302` $\rightarrow$ `sexo`
     - `estrato` $\rightarrow$ `Estrato_Social`

2. **Hemoglobina (`hemoglobina.csv`)**:
   - Incorpora la lectura directa por método HemoCue (`hb02` $\rightarrow$ `Nivel_Hemoglobina`), altitud geográfica (`ALTITUD` $\rightarrow$ `Altitud_Metros`) y control de género (`h0302` $\rightarrow$ `Sexo_Biologico`).

3. **Cuestionario de Frecuencia Alimentaria (`alimentos.csv`)**:
   - Archivo con estructura vertical/longitudinal.
   - Aplica filtro regex sobre la columna de alimentos: `str.contains('refresco|carne', case=False, na=False)`.
   - Aplica una tabla pivote (`pivot_table`) con `index='Folio_Paciente'`, `columns='alimento'` y `values='pa1'` (días de consumo semanal), desanidando los alimentos a columnas independientes.

4. **Fusión Relacional (Merge)**:
   - Realiza dos operaciones sucesivas de `pd.merge(..., on='Folio_Paciente', how='inner')`.
   - Garantiza que solo los participantes que completaron las 3 secciones formen parte de `tabla_maestra.csv`.

---

### 3.2 Fase 2: Limpieza, Coerción y Criterios Biológicos OMS ([`scripts/2_limpieza_datos.py`](file:///g:/Mi%20unidad/Drive.alumno.udg.mx/Proyectos/Analisis-Epidemiologico-ENSANUT/scripts/2_limpieza_datos.py))

1. **Sanitización Numérica y Tipificación**:
   - Estandariza comas decimales residuales mediante `.astype(str).str.replace(',', '.')`.
   - Convierte mediante `pd.to_numeric(..., errors='coerce')` para convertir errores alfanuméricos a `NaN`.
   - Imputa con `0` días de consumo a los valores ausentes en variables dietéticas (`Refresco Normal`, `Carne de res`).

2. **Criterios de Inclusión y Plausibilidad Biológica OMS**:
   Para eliminar sesgos por errores de digitación en campo, códigos de no respuesta (e.g. `999` o `888`) y registros incompatibles con la fisiología humana en cohortes adultas:

| Variable | Criterio de Inclusión | Justificación Fisiológica y Epidemiológica |
| :--- | :---: | :--- |
| **`edad`** | $[18,\ 100]\text{ años}$ | Excluye población pediátrica sujeta a tablas Z de la OMS y acota a personas adultas. |
| **`Peso_Kg`** | $[30.0,\ 300.0]\text{ kg}$ | Rango de viabilidad ponderal humana adulta. Erradica caquexias extremas o errores de escala. |
| **`Talla_Cm`** | $[100.0,\ 250.0]\text{ cm}$ | Rango de estatura compatible con desarrollo adulto estándar. |
| **`Nivel_Hemoglobina`** | $[5.0,\ 25.0]\text{ g/dL}$ | Valores vitales compatibles fuera de choque hipovolémico terminal o policitemia severa. |

El conjunto resultante se exporta a [`datos/tabla_limpia.csv`](file:///g:/Mi%20unidad/Drive.alumno.udg.mx/Proyectos/Analisis-Epidemiologico-ENSANUT/datos/tabla_limpia.csv).

---

### 3.3 Fase 3: Modelado Estadístico y Visualización ([`scripts/3_analisis_poblacional.py`](file:///g:/Mi%20unidad/Drive.alumno.udg.mx/Proyectos/Analisis-Epidemiologico-ENSANUT/scripts/3_analisis_poblacional.py))

1. **Decodificación de Catálogos Oficiales**:
   - `mapa_estados`: Decodifica las 32 claves del INEGI (1 = Aguascalientes ... 32 = Zacatecas) a `Nombre_Estado`.
   - `mapa_estratos`: Decodifica los 4 estratos sociourbanos de ENSANUT:
     - `1`: `Rural (<2.5k habs)`
     - `2`: `Urbano Bajo (2.5k-15k)`
     - `3`: `Urbano Medio (15k-100k)`
     - `4`: `Metropolitano (>100k)`

2. **Definición Operacional de Obesidad**:
   $$\text{Tiene\_Obesidad}_i = \begin{cases} 1 & \text{si } \text{IMC\_Calculado}_i \ge 30.0\text{ kg/m}^2 \\ 0 & \text{en otro caso} \end{cases}$$

3. **Filtro de Rigor Muestral ($N \ge 10$)**:
   - La agregación estatal descarta aquellas entidades con menos de 10 encuestados con expediente completo, reduciendo la varianza residual y enfocando el análisis en 19 entidades estadísticamente viables.

4. **Inferencia Estadística (Correlación Lineal de Pearson)**:
   $$r = \frac{\sum (X_i - \bar{X})(Y_i - \bar{Y})}{\sqrt{\sum (X_i - \bar{X})^2 \sum (Y_i - \bar{Y})^2}}$$
   Donde $X$ es el promedio estatal de días de consumo de refresco por semana y $Y$ es la prevalencia porcentual de obesidad en la entidad.

5. **Visualización de Gráficos de Alta Resolución**:
   - Exporta tres gráficos de calidad de publicación a `300 DPI` en la carpeta `results/`:
     - [`dispersion_refresco_obesidad.png`](file:///g:/Mi%20unidad/Drive.alumno.udg.mx/Proyectos/Analisis-Epidemiologico-ENSANUT/results/dispersion_refresco_obesidad.png): Regresión lineal con banda de confianza al 95%.
     - [`barras_top_obesidad.png`](file:///g:/Mi%20unidad/Drive.alumno.udg.mx/Proyectos/Analisis-Epidemiologico-ENSANUT/results/barras_top_obesidad.png): Top 10 entidades federativas ordenadas por prevalencia de obesidad.
     - [`barras_estrato_obesidad.png`](file:///g:/Mi%20unidad/Drive.alumno.udg.mx/Proyectos/Analisis-Epidemiologico-ENSANUT/results/barras_estrato_obesidad.png): Comparativa de prevalencia según grado de urbanización.

---

## 4. Diccionario de Variables

| Variable Original | Variable Limpia | Tipo | Descripción | Rango / Valores |
| :--- | :--- | :--- | :--- | :--- |
| `FOLIO_INT` | `Folio_Paciente` | Alfanumérico | Llave primaria de identificación individual de paciente | N/A |
| `entidad` | `Nombre_Estado` | Categórico | Clave INEGI convertida a nombre de la entidad federativa | 1 a 32 (32 estados de México) |
| `estrato` | `Nombre_Estrato` | Categórico | Grado de concentración urbana del asentamiento | 1 (Rural) a 4 (Metropolitano) |
| `h0303` | `edad` | Numérico (`int`) | Edad cronológica cumplida en años | $18 \le \text{edad} \le 100$ |
| `h0302` | `sexo` / `Sexo_Biologico` | Categórico | Sexo biológico del encuestado | 1 = Hombre, 2 = Mujer |
| `an01_1` | `Peso_Kg` | Numérico (`float`) | Peso corporal medido con báscula calibrada | $[30.0,\ 300.0]\text{ kg}$ |
| `an04_1` | `Talla_Cm` | Numérico (`float`) | Estatura medida con estadímetro | $[100.0,\ 250.0]\text{ cm}$ |
| `imc` | `IMC_Calculado` | Numérico (`float`) | Índice de Masa Corporal ($\text{kg/m}^2$) | $\ge 10.0$ |
| `hb02` | `Nivel_Hemoglobina` | Numérico (`float`) | Hemoglobina capilar mediante fotometría HemoCue | $[5.0,\ 25.0]\text{ g/dL}$ |
| `alimento` | `Refresco Normal` | Numérico (`float`) | Días a la semana de ingesta de refresco azucarado | 0 a 7 días |
| (Derivada) | `Tiene_Obesidad` | Binario (`int`) | Indicador clínico de obesidad ($\text{IMC} \ge 30$) | 0 = No, 1 = Sí |

---

## 5. Síntesis de Resultados y Discusión Epidemiológica

### 5.1 Correlación Ecológica ($r = 0.182$)
Se obtuvo un coeficiente de correlación de Pearson de **$r = 0.182$** a nivel macroestatal. 

- **Interpretación:** Existe una asociación positiva moderada. Si bien el consumo frecuente de refresco regular es un catalizador metabólico comprobado de ganancia ponderal, a escala poblacional la prevalencia de obesidad está multifactorialmente determinada por patrones de sedentarismo, nivel socioeconómico y el consumo global de carbohidratos refinados.
- **Entidades Destacadas:** Estados del norte del país como **Tamaulipas** y **Nuevo León** concentran altos niveles de exposición ($>4$ días/semana) acompañados de prevalencias críticas de obesidad superiores al **53%**.

### 5.2 La Paradoja de la Transición Nutricional por Estrato

| Estrato Sociourbano | Población ($N$) | Días Refresco/Semana | Prevalencia de Obesidad (%) |
| :--- | :---: | :---: | :---: |
| **Rural (`<2.5k habs`)** | 111 | 2.57 | **49.55%** |
| **Metropolitano (`>100k habs`)** | 200 | 2.80 | **49.00%** |
| **Urbano Bajo (`2.5k-15k habs`)** | 77 | 3.35 | **48.05%** |
| **Urbano Medio (`15k-100k habs`)** | 95 | **3.38** | **46.32%** |

#### Análisis del Fenómeno:
1. **Zonas Rurales:** Muestran la **mayor prevalencia de obesidad (49.55%)** a pesar de registrar la **menor frecuencia de consumo de refresco (2.57 días)**.
2. **Explicación Epidemiológica:** En el medio rural mexicano opera una transición nutricional acelerada caracterizada por la sustitución de dietas tradicionales ricas en fibra por productos ultraprocesados económicos de alta densidad calórica (harinas y botanas), combinada con barreras de acceso a servicios primarios de salud y diagnósticos tempranos.
3. **Implicación en Políticas Públicas:** Las intervenciones gubernamentales no pueden limitarse únicamente a gravámenes a las bebidas carbonatadas; deben abordar la asequibilidad de alimentos frescos integrales y la educación nutricional en comunidades de baja urbanización.

---

## 6. Limitaciones Metodológicas

1. **Diseño Transversal:** Al tratarse de un estudio observacional transversal, los resultados no establecen causalidad directa, sino correlación poblacional y coexistencia epidemiológica.
2. **Falacia Ecológica:** Las conclusiones obtenidas a nivel agregado (estatal y por estrato) no deben extrapolarse automáticamente como reglas deterministas para individuos particulares.
3. **Sesgo de Recuerdo / Reporte:** El módulo de frecuencia de consumo alimentario (`alimentos.csv`) se basa en autorreporte con ventana temporal retrospectiva de 7 días, susceptible a sesgos de deseabilidad social o memoria.

---

## 7. Instrucciones de Reproducción y Ejecución

### 7.1 Requisitos Previos
- Python 3.10 o superior instalado en el sistema.
- Entorno virtual activado.

### 7.2 Instalación
```bash
# Clonar o situarse en el repositorio
cd Analisis-Epidemiologico-ENSANUT

# Crear y activar entorno virtual
python -m venv .venv

# En Windows (PowerShell):
.venv\Scripts\Activate.ps1
# En Linux/macOS:
# source .venv/bin/activate

# Instalar dependencias requeridas
pip install -r requirements.txt
```

### 7.3 Ejecución del Pipeline Completo
Puede ejecutarse todo el flujo en una sola instrucción:
```bash
python run_pipeline.py
```

O bien, fase por fase:
```bash
python scripts/1_carga_y_fusion.py
python scripts/2_limpieza_datos.py
python scripts/3_analisis_poblacional.py
```
