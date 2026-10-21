import pandas as pd
# pyrefly: ignore [missing-import]
import numpy as np
from pathlib import Path

# Configuración de rutas dinámicas
BASE_DIR = Path(__file__).resolve().parent.parent
DATOS_DIR = BASE_DIR / "datos"

print("1. Cargando la base de datos maestra...")
tabla_maestra = pd.read_csv(DATOS_DIR / 'tabla_maestra.csv')

# -------------------------------------------------------------------
# LIMPIEZA Y CONVERSIÓN NUMÉRICA
# -------------------------------------------------------------------
print("2. Verificando integridad numérica y corrigiendo decimales...")

columnas_medicas = [
    'Peso_Kg', 'Talla_Cm', 'IMC_Calculado', 'Nivel_Hemoglobina',
    'edad', 'sexo'
]

for col in columnas_medicas:
    # Reemplazamos comas por puntos y forzamos a número
    tabla_maestra[col] = tabla_maestra[col].astype(str).str.replace(',', '.')
    tabla_maestra[col] = pd.to_numeric(tabla_maestra[col], errors='coerce')

# Manejo de la dieta: Si la columna no existe o está vacía, asumimos 0 días de consumo
columnas_dieta = ['Refresco Normal', 'Carne de res']
for col in columnas_dieta:
    if col in tabla_maestra.columns:
        tabla_maestra[col] = pd.to_numeric(tabla_maestra[col], errors='coerce').fillna(0)

# -------------------------------------------------------------------
# ELIMINACIÓN DE NULOS Y FILTROS BIOLÓGICOS
# -------------------------------------------------------------------
print("3. Eliminando expedientes incompletos...")
tabla_sin_nulos = tabla_maestra.dropna(subset=columnas_medicas)

print("4. Aplicando filtros biológicos...")
# Agregamos el filtro de edad para estudiar solo a mayores de edad (18 a 100 años)
tabla_limpia = tabla_sin_nulos[
    (tabla_sin_nulos['Peso_Kg'] >= 30.0) & (tabla_sin_nulos['Peso_Kg'] <= 300.0) &
    (tabla_sin_nulos['Talla_Cm'] >= 100.0) & (tabla_sin_nulos['Talla_Cm'] <= 250.0) &
    (tabla_sin_nulos['Nivel_Hemoglobina'] >= 5.0) & (tabla_sin_nulos['Nivel_Hemoglobina'] <= 25.0) &
    (tabla_sin_nulos['edad'] >= 18) & (tabla_sin_nulos['edad'] <= 100)
]

registros_eliminados = len(tabla_maestra) - len(tabla_limpia)
print("\n--- REPORTE DE CALIDAD DE DATOS ---")
print(f"Total de pacientes originales: {len(tabla_maestra)}")
print(f"Registros defectuosos eliminados: {registros_eliminados}")
print(f"Total de pacientes listos para análisis: {len(tabla_limpia)}")

tabla_limpia.to_csv(DATOS_DIR / 'tabla_limpia.csv', index=False)
print(f"¡Limpieza terminada! Datos guardados en '{DATOS_DIR / 'tabla_limpia.csv'}'.")