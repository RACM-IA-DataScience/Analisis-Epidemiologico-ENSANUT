# 📂 Directorio de Datos (Microdatos ENSANUT)

Este directorio está destinado al almacenamiento local de los microdatos oficiales de la **Encuesta Nacional de Salud y Nutrición (ENSANUT)** del Instituto Nacional de Salud Pública (INSP) de México, así como de las tablas generadas por el pipeline ETL.

> [!NOTE]
> Por políticas de control de versiones y tamaño de archivo (>100 MB), los archivos `.csv` están ignorados en Git mediante [`.gitignore`](file:///g:/Mi%20unidad/Drive.alumno.udg.mx/Proyectos/Analisis-Epidemiologico-ENSANUT/.gitignore).

---

## 📥 Archivos Fuente Requeridos

Para ejecutar el pipeline ETL, coloque en esta carpeta los siguientes archivos descargados de ENSANUT (formato delimitado por punto y coma `;` con decimal coma `,`):

1. **`antropometria.csv`**:
   - Contiene mediciones antropométricas (`an01_1` Peso, `an04_1` Talla, `imc` IMC) y datos sociodemográficos básicos (`FOLIO_INT`, `entidad`, `upm`, `estrato`, `h0303` edad, `h0302` sexo).
2. **`hemoglobina.csv`**:
   - Contiene mediciones de laboratorio en campo (`hb02` Hemoglobina vía HemoCue, `ALTITUD` Altitud geográfica) y demografía (`FOLIO_INT`, `h0302` sexo).
3. **`alimentos.csv`**:
   - Contiene el cuestionario de frecuencia de consumo alimentario (`FOLIO_INT`, `alimento`, `pa1` frecuencia/días de consumo semanal).

---

## 🔄 Archivos Generados por el Pipeline

Al ejecutar los scripts del proyecto se generarán automáticamente:

- **`tabla_maestra.csv`** (Fase 1: [`scripts/1_carga_y_fusion.py`](file:///g:/Mi%20unidad/Drive.alumno.udg.mx/Proyectos/Analisis-Epidemiologico-ENSANUT/scripts/1_carga_y_fusion.py)):
  - Consolidado relacional mediante `Inner Join` por `Folio_Paciente`.
- **`tabla_limpia.csv`** (Fase 2: [`scripts/2_limpieza_datos.py`](file:///g:/Mi%20unidad/Drive.alumno.udg.mx/Proyectos/Analisis-Epidemiologico-ENSANUT/scripts/2_limpieza_datos.py)):
  - Base saneada con coerción numérica, imputación dietética y aplicación de filtros de plausibilidad biológica OMS para cohortes adultas (18 a 100 años).
