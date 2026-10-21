import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# Configuración de rutas dinámicas
BASE_DIR = Path(__file__).resolve().parent.parent
DATOS_DIR = BASE_DIR / "datos"
RESULTS_DIR = BASE_DIR / "results"

# Asegurar que el directorio de resultados existe
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

print("====================================================================")
print("   INICIANDO ANÁLISIS EPIDEMIOLÓGICO POBLACIONAL (ENSANUT)   ")
print("====================================================================\n")

# -------------------------------------------------------------------
# FASE 1: CARGA DE DATOS Y MAPEO DE DICCIONARIOS
# -------------------------------------------------------------------
try:
    df = pd.read_csv(DATOS_DIR / 'tabla_limpia.csv')
except FileNotFoundError:
    print(f"Error: No se encontró 'tabla_limpia.csv' en {DATOS_DIR}. Ejecuta primero '2_limpieza_datos.py'.")
    exit()

# Diccionarios Oficiales
mapa_estados = {
    1: 'Aguascalientes', 2: 'Baja California', 3: 'Baja California Sur',
    4: 'Campeche', 5: 'Coahuila', 6: 'Colima', 7: 'Chiapas', 8: 'Chihuahua',
    9: 'Ciudad de México', 10: 'Durango', 11: 'Guanajuato', 12: 'Guerrero',
    13: 'Hidalgo', 14: 'Jalisco', 15: 'México', 16: 'Michoacán',
    17: 'Morelos', 18: 'Nayarit', 19: 'Nuevo León', 20: 'Oaxaca',
    21: 'Puebla', 22: 'Querétaro', 23: 'Quintana Roo', 24: 'San Luis Potosí',
    25: 'Sinaloa', 26: 'Sonora', 27: 'Tabasco', 28: 'Tamaulipas',
    29: 'Tlaxcala', 30: 'Veracruz', 31: 'Yucatán', 32: 'Zacatecas'
}

mapa_estratos = {
    1: 'Rural (<2.5k habs)',
    2: 'Urbano Bajo (2.5k-15k)',
    3: 'Urbano Medio (15k-100k)',
    4: 'Metropolitano (>100k)'
}

# Inyectamos los nombres legibles
df['Nombre_Estado'] = df['Estado_Rep'].map(mapa_estados)
df['Nombre_Estrato'] = df['Estrato_Social'].map(mapa_estratos)

# Variables predictivas
df['Tiene_Obesidad'] = np.where(df['IMC_Calculado'] >= 30.0, 1, 0)
df['Refresco Normal'] = pd.to_numeric(df['Refresco Normal'], errors='coerce').fillna(0)

sns.set_theme(style="whitegrid", palette="muted")


# -------------------------------------------------------------------
# FASE 2: ANÁLISIS MACRO-GEOGRÁFICO
# -------------------------------------------------------------------
resumen_estatal = df.groupby('Nombre_Estado').agg(
    Poblacion_Encuestada=('Folio_Paciente', 'count'),
    Promedio_IMC=('IMC_Calculado', 'mean'),
    Dias_Refresco_Promedio=('Refresco Normal', 'mean'),
    Prevalencia_Obesidad=('Tiene_Obesidad', lambda x: (x.sum() / len(x)) * 100)
).reset_index()

# EL FILTRO DEL RIGOR: Solo estados con muestra suficiente
resumen_estatal = resumen_estatal[resumen_estatal['Poblacion_Encuestada'] >= 10]
resumen_estatal = resumen_estatal.sort_values(by='Dias_Refresco_Promedio', ascending=False)
correlacion = resumen_estatal['Dias_Refresco_Promedio'].corr(resumen_estatal['Prevalencia_Obesidad'])

print("--- TOP ESTADOS POR CONSUMO DE REFRESCO Y SU IMPACTO EN OBESIDAD ---")
print(resumen_estatal.to_string(index=False, formatters={
    'Promedio_IMC': '{:,.2f}'.format,
    'Dias_Refresco_Promedio': '{:,.2f}'.format,
    'Prevalencia_Obesidad': '{:,.2f}%'.format
}))

print("\n--- CONCLUSIÓN EPIDEMIOLÓGICA ---")
print(f"Correlación de Pearson (Consumo de Refresco vs Prevalencia de Obesidad): {correlacion:.3f}")
if correlacion > 0.5:
    print("Resultado: Fuerte asociación a nivel poblacional. Los estados que toman más refresco tienen tasas de obesidad más altas.")
elif correlacion > 0:
    print("Resultado: Asociación moderada. Hay una tendencia al alta, pero otros factores (como sedentarismo) también influyen en estos estados.")
else:
    print("Resultado: No se encontró correlación lineal directa a nivel macropoblacional en esta muestra.")


# -------------------------------------------------------------------
# FASE 3: ANÁLISIS POR ESTRATO SOCIOECONÓMICO
# -------------------------------------------------------------------
resumen_estrato = df.groupby('Nombre_Estrato').agg(
    Poblacion_Encuestada=('Folio_Paciente', 'count'),
    Dias_Refresco_Promedio=('Refresco Normal', 'mean'),
    Prevalencia_Obesidad=('Tiene_Obesidad', lambda x: (x.sum() / len(x)) * 100)
).reset_index()

resumen_estrato = resumen_estrato.sort_values(by='Prevalencia_Obesidad', ascending=False)

print("\n--- IMPACTO DEL ESTRATO EN LA OBESIDAD ---")
print(resumen_estrato.to_string(index=False, formatters={
    'Dias_Refresco_Promedio': '{:,.2f}'.format,
    'Prevalencia_Obesidad': '{:,.2f}%'.format
}))


# -------------------------------------------------------------------
# FASE 4: ARQUITECTURA VISUAL
# -------------------------------------------------------------------
print("\nRenderizando gráficas descriptivas...")

# --- GRÁFICO 1: Dispersión ---
plt.figure(figsize=(12, 7))
sns.regplot(
    x='Dias_Refresco_Promedio',
    y='Prevalencia_Obesidad',
    data=resumen_estatal,
    scatter_kws={'s': 100, 'alpha': 0.6, 'color': '#2c3e50'},
    line_kws={'color': '#e74c3c', 'linewidth': 2}
)

for i in range(resumen_estatal.shape[0]):
    plt.text(
        x=resumen_estatal.Dias_Refresco_Promedio.iloc[i] + 0.03,
        y=resumen_estatal.Prevalencia_Obesidad.iloc[i],
        s=resumen_estatal.Nombre_Estado.iloc[i][:4],
        fontsize=9, color='black', alpha=0.8
    )

plt.title('Dispersión de Estados: Consumo de Refresco vs Obesidad (ENSANUT)', fontsize=14, pad=15)
plt.xlabel('Promedio Estatal: Días de consumo de refresco a la semana', fontsize=12)
plt.ylabel('Prevalencia de Obesidad (%)', fontsize=12)
plt.text(
    resumen_estatal['Dias_Refresco_Promedio'].min() * 1.05,
    resumen_estatal['Prevalencia_Obesidad'].max() * 0.95,
    f'R de Pearson: {correlacion:.3f}',
    fontsize=12, bbox=dict(facecolor='white', alpha=0.9, edgecolor='gray')
)
plt.tight_layout()
plt.savefig(RESULTS_DIR / 'dispersion_refresco_obesidad.png', dpi=300)
plt.show()
plt.close()

# --- GRÁFICO 2: Barras Top Estados ---
plt.figure(figsize=(12, 6))
top_10_obesidad = resumen_estatal.sort_values(by='Prevalencia_Obesidad', ascending=False).head(10)
sns.barplot(
    x='Nombre_Estado',
    y='Prevalencia_Obesidad',
    data=top_10_obesidad,
    palette='flare',
    hue='Nombre_Estado',
    legend=False,
    order=top_10_obesidad['Nombre_Estado']
)
plt.title('Top 10 Entidades Federativas con Mayor Prevalencia de Obesidad', fontsize=14, pad=15)
plt.xlabel('Entidad Federativa', fontsize=12)
plt.ylabel('Prevalencia de Obesidad (%)', fontsize=12)
plt.ylim(0, 100)
plt.xticks(rotation=45, ha='right')

for index, value in enumerate(top_10_obesidad['Prevalencia_Obesidad']):
    plt.text(index, value + 2, f'{value:.1f}%', ha='center', fontsize=11, fontweight='bold')
plt.tight_layout()
plt.savefig(RESULTS_DIR / 'barras_top_obesidad.png', dpi=300)
plt.show()
plt.close()

# --- GRÁFICO 3: Barras Estrato ---
plt.figure(figsize=(10, 6))
sns.barplot(
    x='Nombre_Estrato',
    y='Prevalencia_Obesidad',
    data=resumen_estrato,
    palette='viridis',
    hue='Nombre_Estrato',
    legend=False,
    order=resumen_estrato['Nombre_Estrato']
)
plt.title('Prevalencia de Obesidad por Entorno Socio-Urbano', fontsize=14, pad=15)
plt.xlabel('Tipo de Asentamiento Poblacional', fontsize=12)
plt.ylabel('Prevalencia de Obesidad (%)', fontsize=12)
plt.ylim(0, 100)

for index, value in enumerate(resumen_estrato['Prevalencia_Obesidad']):
    plt.text(index, value + 2, f'{value:.1f}%', ha='center', fontsize=12, fontweight='bold')
plt.tight_layout()
plt.savefig(RESULTS_DIR / 'barras_estrato_obesidad.png', dpi=300)
plt.show()
plt.close()