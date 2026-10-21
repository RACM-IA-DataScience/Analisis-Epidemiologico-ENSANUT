import pandas as pd
from pathlib import Path

# Configuración de rutas dinámicas
BASE_DIR = Path(__file__).resolve().parent.parent
DATOS_DIR = BASE_DIR / "datos"

print("Iniciando extracción de datos ENSANUT...")

# -------------------------------------------------------------------
# 1. ANTROPOMETRÍA Y EDAD
# -------------------------------------------------------------------
# Mapeo actualizado incluyendo la edad del paciente
nombres_antro = {
    'FOLIO_INT': 'Folio_Paciente',
    'entidad': 'Estado_Rep',
    'upm': 'UPM_Zona',
    'an01_1': 'Peso_Kg',
    'an04_1': 'Talla_Cm',
    'imc': 'IMC_Calculado',
    'h0303': 'edad',
    'h0302': 'sexo',
    'estrato': 'Estrato_Social'
}

# Ajusta el nombre del archivo csv original de antropometría según lo tengas guardado
df_antro = pd.read_csv(DATOS_DIR / 'antropometria.csv', sep=';', decimal=',')

# Filtramos y renombramos solo las columnas que nos interesan
df_antro = df_antro.rename(columns=nombres_antro)[list(nombres_antro.values())]


# -------------------------------------------------------------------
# 2. HEMOGLOBINA Y SEXO BIOLÓGICO
# -------------------------------------------------------------------
# Mapeo actualizado corrigiendo a hb02 e inyectando el sexo
nombres_hemo = {
    'FOLIO_INT': 'Folio_Paciente',
    'hb02': 'Nivel_Hemoglobina',   # <-- Corrección clínica (HemoCue)
    'ALTITUD': 'Altitud_Metros',
    'h0302': 'Sexo_Biologico'      # <-- Inyección de Género (1=Hombre, 2=Mujer)
}

# Leemos con formato europeo/mexicano (sep=';', decimal=',')
df_hemo = pd.read_csv(DATOS_DIR / 'hemoglobina.csv', sep=';', decimal=',')
df_hemo = df_hemo.rename(columns=nombres_hemo)[list(nombres_hemo.values())]


# -------------------------------------------------------------------
# 3. CUESTIONARIO DE ALIMENTOS
# -------------------------------------------------------------------
print("Procesando la tabla compleja de alimentos...")

# Leemos con el separador correcto y apagamos la advertencia de memoria
df_alimentos_crudo = pd.read_csv(DATOS_DIR / 'alimentos.csv', sep=';', decimal=',', low_memory=False)

# Renombramos el folio para que coincida con las otras tablas
df_alimentos_crudo.rename(columns={'FOLIO_INT': 'Folio_Paciente'}, inplace=True)

# Filtramos usando el nombre exacto de la columna: 'alimento'
alimentos_filtrados = df_alimentos_crudo[
    df_alimentos_crudo['alimento'].str.contains('refresco|carne', case=False, na=False)
]

# Transformamos las filas en columnas individuales usando 'pa1' para los valores numéricos
df_alimentos = alimentos_filtrados.pivot_table(
    index='Folio_Paciente',
    columns='alimento',
    values='pa1',
    aggfunc='first'
).reset_index()


# -------------------------------------------------------------------
# 4. FUSIÓN DE EXPEDIENTES (MERGE)
# -------------------------------------------------------------------
print("Fusionando expedientes de forma segura...")

# Cruzamos las bases de datos usando el Folio del Paciente como llave maestra.
# Usamos how='inner' para conservar únicamente a los pacientes que existen en las tres encuestas.
df_parcial = pd.merge(df_antro, df_hemo, on='Folio_Paciente', how='inner')
tabla_maestra = pd.merge(df_parcial, df_alimentos, on='Folio_Paciente', how='inner')


# -------------------------------------------------------------------
# 5. EXPORTACIÓN DEL ARCHIVO MAESTRO
# -------------------------------------------------------------------
# Guardamos el resultado con index=False para evitar columnas numéricas residuales
tabla_maestra.to_csv(DATOS_DIR / 'tabla_maestra.csv', index=False)

print(f"\n¡Éxito! Total de pacientes consolidados: {len(tabla_maestra)}")
print(tabla_maestra.head())