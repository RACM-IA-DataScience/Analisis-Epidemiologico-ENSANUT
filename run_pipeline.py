"""
Pipeline Orchestrator - Análisis Epidemiológico ENSANUT
Ejecuta secuencialmente las 3 fases del pipeline ETL y análisis estadístico:
  1. scripts/1_carga_y_fusion.py
  2. scripts/2_limpieza_datos.py
  3. scripts/3_analisis_poblacional.py
"""

import sys
import time
import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
SCRIPTS_DIR = BASE_DIR / "scripts"

PASOS = [
    ("Fase 1: Ingesta, Pivoteo y Fusión Relacional", SCRIPTS_DIR / "1_carga_y_fusion.py"),
    ("Fase 2: Limpieza, Coerción y Filtros OMS", SCRIPTS_DIR / "2_limpieza_datos.py"),
    ("Fase 3: Análisis Epidemiológico y Visualización", SCRIPTS_DIR / "3_analisis_poblacional.py"),
]


def ejecutar_pipeline():
    print("=" * 70)
    print(" 🏥 PIPELINE EPIDEMIOLÓGICO POBLACIONAL (ENSANUT) - EJECUCIÓN TOTAL")
    print("=" * 70)
    inicio_total = time.time()

    python_exe = sys.executable

    for idx, (nombre_fase, script_path) in enumerate(PASOS, start=1):
        if not script_path.exists():
            print(f"\n❌ Error: No se encontró el script en: {script_path}")
            sys.exit(1)

        print(f"\n[{idx}/3] Ejecutando: {nombre_fase}...")
        print(f"     Script: {script_path.name}")
        print("-" * 70)

        t0 = time.time()
        proceso = subprocess.run([python_exe, str(script_path)])
        dt = time.time() - t0

        if proceso.returncode != 0:
            print(f"\n❌ Fallo en {nombre_fase} (código de salida: {proceso.returncode})")
            sys.exit(proceso.returncode)

        print(f"✔️ {nombre_fase} completada con éxito en {dt:.2f} s")

    tiempo_total = time.time() - inicio_total
    print("\n" + "=" * 70)
    print(f"🎉 Pipeline completado exitosamente en {tiempo_total:.2f} segundos.")
    print("   Gráficas generadas en: ./results/")
    print("   Datos procesados en:   ./datos/")
    print("=" * 70)


if __name__ == "__main__":
    ejecutar_pipeline()
