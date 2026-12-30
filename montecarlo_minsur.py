# -*- coding: utf-8 -*-
"""
ANALISIS MONTE CARLO - MINSUR / MINA JUSTA SUBTERRANEA

Lee las 2,000 corridas de DATOS_MONTECARLO.xlsx y genera:
1) Resumen estadistico y probabilidades.
2) Archivo Excel con resultados y correlaciones.
3) Histogramas de VAN y distribuciones de dias de El Nino.

IMPORTANTE:
Este archivo analiza las simulaciones ya calculadas en Excel.
No reconstruye el motor financiero original porque el libro compartido
no incluye las hojas "Cap4 Supuestos" y "Cap4 Motor".
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# ---------------------------------------------------------------------
# CONFIGURACION
# ---------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
ARCHIVO_ENTRADA = BASE_DIR / "DATOS_MONTECARLO.xlsx"
CARPETA_SALIDA = BASE_DIR / "RESULTADOS_MONTECARLO"
HOJA = 0
FILA_ENCABEZADOS = 4       # Encabezados en la fila 5 de Excel
ANIO_FINAL = 2044
NOMBRE_EMPRESA = "Minsur - Mina Justa Subterránea"

CARPETA_SALIDA.mkdir(exist_ok=True)

# Columnas existentes en el archivo proporcionado
COLUMNAS_REQUERIDAS = [
    "Corrida",
    "Episodio Cu",
    "VAN Cu UG",
    "Recup. Cu",
    "TIR Cu",
    "Días Niño",
    "Nivel costo",
    "VAN Niño UG",
    "Recup. Niño",
    "TIR Niño",
    "VAN Cu Minsur",
    "VAN Niño Minsur",
]

COLUMNAS_NUMERICAS = [
    "VAN Cu UG", "Recup. Cu", "TIR Cu",
    "Días Niño", "Nivel costo",
    "VAN Niño UG", "Recup. Niño", "TIR Niño",
    "VAN Cu Minsur", "VAN Niño Minsur",
]


def cargar_datos(ruta):
    """Carga y valida la tabla de simulaciones."""
    if not ruta.exists():
        raise FileNotFoundError(
            f"No se encontró {ruta}. Coloca el Excel en la misma carpeta "
            "que este script o modifica ARCHIVO_ENTRADA."
        )

    datos = pd.read_excel(
        ruta,
        sheet_name=HOJA,
        header=FILA_ENCABEZADOS,
        engine="openpyxl"
    )

    datos.columns = [str(c).strip() for c in datos.columns]

    faltantes = [c for c in COLUMNAS_REQUERIDAS if c not in datos.columns]
    if faltantes:
        raise ValueError(
            "Faltan columnas necesarias en el Excel: " + ", ".join(faltantes)
        )

    datos = datos.dropna(subset=["Corrida"]).copy()

    for col in COLUMNAS_NUMERICAS:
        datos[col] = pd.to_numeric(datos[col], errors="coerce")

    datos = datos.dropna(subset=["VAN Cu UG", "VAN Niño UG"])

    if datos.empty:
        raise ValueError("No se encontraron simulaciones numéricas válidas.")

    return datos


def resumen_variable(serie, escenario, indicador):
    """Calcula estadísticos descriptivos de una variable."""
    x = pd.to_numeric(serie, errors="coerce").dropna()

    if x.empty:
        return None

    return {
        "Escenario": escenario,
        "Indicador": indicador,
        "N": int(x.size),
        "Media": x.mean(),
        "Mediana": x.median(),
        "Desv. estándar": x.std(ddof=1),
        "Mínimo": x.min(),
        "P5": x.quantile(0.05),
        "P25": x.quantile(0.25),
        "P75": x.quantile(0.75),
        "P95": x.quantile(0.95),
        "Máximo": x.max(),
    }


def probabilidad_recuperacion(serie):
    """Probabilidad de recuperar después del horizonte de evaluación."""
    x = pd.to_numeric(serie, errors="coerce").dropna()
    if x.empty:
        return np.nan
    return (x > ANIO_FINAL).mean()


def construir_resumen(datos):
    filas = []

    variables = [
        ("Precio del cobre", "VAN Cu UG"),
        ("Precio del cobre", "TIR Cu"),
        ("Precio del cobre", "Recup. Cu"),
        ("Precio del cobre", "VAN Cu Minsur"),
        ("El Niño", "VAN Niño UG"),
        ("El Niño", "TIR Niño"),
        ("El Niño", "Recup. Niño"),
        ("El Niño", "Días Niño"),
        ("El Niño", "Nivel costo"),
        ("El Niño", "VAN Niño Minsur"),
    ]

    for escenario, indicador in variables:
        fila = resumen_variable(datos[indicador], escenario, indicador)
        if fila:
            filas.append(fila)

    resumen = pd.DataFrame(filas)

    # Probabilidades calculables con los resultados existentes.
    probabilidades = []
    van_cols = [
        ("Precio del cobre - VAN Unidad/Gestión", "VAN Cu UG"),
        ("Precio del cobre - VAN Minsur", "VAN Cu Minsur"),
        ("El Niño - VAN Unidad/Gestión", "VAN Niño UG"),
        ("El Niño - VAN Minsur", "VAN Niño Minsur"),
    ]

    for nombre, col in van_cols:
        x = datos[col].dropna()
        probabilidades.append({
            "Escenario / indicador": nombre,
            "Probabilidad VAN negativo": (x < 0).mean(),
            "Probabilidad VAN no negativo": (x >= 0).mean(),
            "Probabilidad recuperación después de 2044": np.nan,
            "N": len(x),
        })

    for escenario, col in [
        ("Precio del cobre", "Recup. Cu"),
        ("El Niño", "Recup. Niño"),
    ]:
        x = datos[col].dropna()
        probabilidades.append({
            "Escenario / indicador": f"{escenario} - año de recuperación",
            "Probabilidad VAN negativo": np.nan,
            "Probabilidad VAN no negativo": np.nan,
            "Probabilidad recuperación después de 2044": (x > ANIO_FINAL).mean(),
            "N": len(x),
        })

    return resumen, pd.DataFrame(probabilidades)


def graficar_histogramas(datos):
    """Guarda histogramas de VAN y días de interrupción."""
    graficos = [
        ("VAN Cu UG", "VAN - escenario de precio del cobre",
         "VAN (unidades del archivo)", "hist_van_cobre.png"),
        ("VAN Niño UG", "VAN - escenario El Niño",
         "VAN (unidades del archivo)", "hist_van_nino.png"),
        ("VAN Cu Minsur", "VAN Minsur - escenario precio del cobre",
         "VAN (unidades del archivo)", "hist_van_minsur_cobre.png"),
        ("VAN Niño Minsur", "VAN Minsur - escenario El Niño",
         "VAN (unidades del archivo)", "hist_van_minsur_nino.png"),
        ("Días Niño", "Distribución de días de interrupción por El Niño",
         "Días", "hist_dias_nino.png"),
    ]

    for columna, titulo, eje_x, archivo in graficos:
        serie = datos[columna].dropna()
        if serie.empty:
            continue

        plt.figure(figsize=(10, 5.5))
        plt.hist(serie, bins=30, edgecolor="black", alpha=0.8)
        plt.axvline(serie.mean(), linestyle="--",
                    label=f"Media: {serie.mean():,.2f}")
        plt.axvline(serie.median(), linestyle=":",
                    label=f"Mediana: {serie.median():,.2f}")
        plt.title(titulo)
        plt.xlabel(eje_x)
        plt.ylabel("Frecuencia")
        plt.legend()
        plt.grid(axis="y", alpha=0.25)
        plt.tight_layout()
        plt.savefig(CARPETA_SALIDA / archivo, dpi=180)
        plt.close()


def graficar_comparacion(datos):
    """Compara las distribuciones de VAN por escenario."""
    series = [
        datos["VAN Cu UG"].dropna(),
        datos["VAN Niño UG"].dropna(),
    ]

    plt.figure(figsize=(9, 5.5))
    plt.boxplot(series, tick_labels=["Precio del cobre", "El Niño"],
                showmeans=True)
    plt.title("Comparación de VAN por escenario")
    plt.ylabel("VAN (unidades del archivo)")
    plt.grid(axis="y", alpha=0.25)
    plt.tight_layout()
    plt.savefig(CARPETA_SALIDA / "comparacion_van.png", dpi=180)
    plt.close()


def generar_informe(datos, resumen, probabilidades):
    """Exporta resultados y hojas de apoyo a Excel."""
    correlaciones = datos[
        ["VAN Cu UG", "TIR Cu", "Días Niño", "Nivel costo",
         "VAN Niño UG", "TIR Niño", "VAN Cu Minsur", "VAN Niño Minsur"]
    ].corr(numeric_only=True)

    notas = pd.DataFrame({
        "Observación": [
            "El archivo fuente contiene resultados de 2,000 corridas.",
            "El script analiza los resultados existentes; no recalcula los flujos FCFF/FCFE.",
            "Las hojas Cap4 Supuestos y Cap4 Motor no están incluidas en el archivo recibido.",
            "La probabilidad de VAN negativo se calcula sobre los VAN disponibles.",
            "La recuperación posterior a 2044 se calcula comparando el año de recuperación con 2044.",
            "No se calcula probabilidad de operar bajo el punto de equilibrio: faltan ventas/producción simuladas y punto de equilibrio por corrida.",
            "Verificar que las unidades monetarias de cada VAN sean consistentes antes de presentar resultados."
        ]
    })

    salida = CARPETA_SALIDA / "Informe_MonteCarlo_Minsur.xlsx"
    with pd.ExcelWriter(salida, engine="openpyxl") as writer:
        resumen.to_excel(writer, sheet_name="Resumen estadístico", index=False)
        probabilidades.to_excel(writer, sheet_name="Probabilidades", index=False)
        correlaciones.to_excel(writer, sheet_name="Correlaciones")
        datos.to_excel(writer, sheet_name="Simulaciones", index=False)
        notas.to_excel(writer, sheet_name="Notas metodológicas", index=False)

        # Ajuste básico del ancho de columnas.
        for ws in writer.book.worksheets:
            ws.freeze_panes = "A2"
            for col in ws.columns:
                letra = col[0].column_letter
                max_len = max(
                    (len(str(c.value)) for c in col if c.value is not None),
                    default=10
                )
                ws.column_dimensions[letra].width = min(max(max_len + 2, 12), 48)

    return salida


def main():
    datos = cargar_datos(ARCHIVO_ENTRADA)
    resumen, probabilidades = construir_resumen(datos)

    graficar_histogramas(datos)
    graficar_comparacion(datos)

    archivo_informe = generar_informe(datos, resumen, probabilidades)

    print("\n" + "=" * 65)
    print(f"ANÁLISIS MONTE CARLO | {NOMBRE_EMPRESA}")
    print("=" * 65)
    print(f"Corridas procesadas: {len(datos):,}")
    print(f"Horizonte de evaluación: hasta {ANIO_FINAL}")
    print("\nRESUMEN ESTADÍSTICO")
    print(resumen.to_string(index=False, float_format=lambda x: f"{x:,.4f}"))

    print("\nPROBABILIDADES")
    print(probabilidades.to_string(index=False, float_format=lambda x: f"{x:.2%}"))

    print("\nArchivos generados:")
    print(f"- {archivo_informe}")
    print(f"- Gráficos PNG en: {CARPETA_SALIDA.resolve()}")
    print("\nNota: no se estima la probabilidad de operar bajo el punto de equilibrio")
    print("porque el archivo no contiene ventas/producción y PE para cada corrida.")


if __name__ == "__main__":
    main()
