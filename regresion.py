from pathlib import Path
import unicodedata

import matplotlib.pyplot as plt
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split


ARCHIVO_EXCEL = Path(
    r"C:\Users\USER\Downloads\Minsur_IGBVL_Beta_1995_2025_CORREGIDO.xlsx"
)
HOJA = "Beta 1995-2025"
ANIO_INICIO = 1995
ANIO_FIN = 2025


def clave(texto):
    """Crea una clave comparable, incluso si Excel muestra caracteres dañados."""
    texto = str(texto).replace("�", "n")
    texto = unicodedata.normalize("NFKD", texto)
    return "".join(caracter for caracter in texto if not unicodedata.combining(caracter)).lower()


def columna_rendimiento(columnas, activo):
    return next(
        (columna for columna in columnas if "rend" in clave(columna) and activo in clave(columna)),
        None,
    )


def main():
    if not ARCHIVO_EXCEL.exists():
        raise FileNotFoundError(f"No se encontró el archivo de Excel: {ARCHIVO_EXCEL}")

    df = pd.read_excel(ARCHIVO_EXCEL, sheet_name=HOJA)
    columna_anio = next((columna for columna in df.columns if clave(columna).startswith("ano")), None)
    columna_minsur = columna_rendimiento(df.columns, "minsur")
    columna_igbvl = columna_rendimiento(df.columns, "igbvl")

    faltantes = [
        nombre
        for nombre, columna in {
            "Año": columna_anio,
            "Rend. Minsur": columna_minsur,
            "Rend. IGBVL": columna_igbvl,
        }.items()
        if columna is None
    ]
    if faltantes:
        raise KeyError(f"Faltan estas columnas en la hoja '{HOJA}': {faltantes}")

    datos = df[[columna_anio, columna_minsur, columna_igbvl]].copy()
    datos.columns = ["anio", "rendimiento_minsur", "rendimiento_igbvl"]
    datos = datos.apply(pd.to_numeric, errors="coerce").dropna()
    datos = datos.loc[datos["anio"].between(ANIO_INICIO, ANIO_FIN)].sort_values("anio")

    if len(datos) < 3:
        raise ValueError("Se requieren al menos tres observaciones anuales válidas.")
    if datos["anio"].min() > ANIO_INICIO or datos["anio"].max() < ANIO_FIN:
        raise ValueError(
            "La cobertura no abarca todo el período solicitado. "
            f"Cobertura encontrada: {int(datos['anio'].min())}–{int(datos['anio'].max())}."
        )

    X = datos[["rendimiento_igbvl"]]
    y = datos["rendimiento_minsur"]

    # Beta oficial: ajuste con todas las observaciones anuales disponibles.
    modelo_total = LinearRegression().fit(X, y)
    beta = modelo_total.coef_[0]
    alfa = modelo_total.intercept_
    r2_total = modelo_total.score(X, y)

    # Métricas fuera de muestra, con una partición reproducible del 20 %.
    X_entrenamiento, X_prueba, y_entrenamiento, y_prueba = train_test_split(
        X, y, test_size=0.20, random_state=42
    )
    modelo_prueba = LinearRegression().fit(X_entrenamiento, y_entrenamiento)
    predicciones_prueba = modelo_prueba.predict(X_prueba)

    print("--- RESULTADOS: Minsur vs. IGBVL (1995–2025) ---")
    print(f"Observaciones anuales válidas: {len(datos)}")
    print(f"Beta: {beta:.6f}")
    print(f"Alfa: {alfa:.6f}")
    print(f"R2 (muestra completa): {r2_total:.6f}")
    print(f"R2 en prueba: {r2_score(y_prueba, predicciones_prueba):.4f}")
    print(f"MAE en prueba: {mean_absolute_error(y_prueba, predicciones_prueba):.6f}")
    print(f"RMSE en prueba: {mean_squared_error(y_prueba, predicciones_prueba) ** 0.5:.6f}")

    X_ordenado = X.sort_values("rendimiento_igbvl")
    plt.figure(figsize=(9, 6))
    plt.scatter(X * 100, y * 100, color="#1f77b4", alpha=0.7, label="Rendimiento anual")
    plt.plot(
        X_ordenado * 100,
        modelo_total.predict(X_ordenado) * 100,
        color="crimson",
        linewidth=2,
        label=f"Regresión lineal (β = {beta:.4f})",
    )
    plt.xlabel("Rendimiento anual IGBVL (%)")
    plt.ylabel("Rendimiento anual Minsur (%)")
    plt.title("Beta de Minsur respecto al IGBVL (1995–2025)")
    plt.legend()
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
