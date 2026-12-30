from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split


# Actualiza esta ruta si el archivo se mueve.
ARCHIVO_EXCEL = Path(r"C:\Users\USER\Documents\Plantilla_Beta_MINSURI1_2016_2025.xlsx")
HOJA = "Datos_Beta"
COLUMNA_MERCADO = "Rendimiento mercado"
COLUMNA_MINSUR = "Rendimiento MINSURI1"
COLUMNA_PRECIO_MINSUR = "Precio cierre MINSURI1 (PEN)"


def main():
    if not ARCHIVO_EXCEL.exists():
        raise FileNotFoundError(f"No se encontró el archivo de Excel: {ARCHIVO_EXCEL}")

    df = pd.read_excel(ARCHIVO_EXCEL, sheet_name=HOJA)
    columnas = [COLUMNA_MERCADO, COLUMNA_MINSUR]
    faltantes = set(columnas) - set(df.columns)
    if faltantes:
        raise KeyError(f"Faltan estas columnas en la hoja '{HOJA}': {sorted(faltantes)}")

    datos = df[columnas].apply(pd.to_numeric, errors="coerce").dropna()

    # Algunas plantillas de Excel tienen fórmulas de rendimiento sin valores
    # calculados/guardados. En ese caso se calculan desde precio e índice.
    if len(datos) < 3:
        # Se busca por el final del texto para tolerar una tilde mal codificada
        # en el encabezado del archivo (p. ej., "Índice mercado" o "�ndice mercado").
        columna_indice = next(
            (col for col in df.columns if str(col).strip().lower().endswith("ndice mercado")),
            None,
        )
        if COLUMNA_PRECIO_MINSUR in df.columns and columna_indice is not None:
            columnas_base = [COLUMNA_PRECIO_MINSUR, columna_indice]
            base = df[columnas_base].apply(pd.to_numeric, errors="coerce")
            datos = pd.DataFrame(
                {
                    COLUMNA_MINSUR: base[COLUMNA_PRECIO_MINSUR].pct_change(),
                    COLUMNA_MERCADO: base[columna_indice].pct_change(),
                }
            ).replace([float("inf"), float("-inf")], pd.NA).dropna()
            print("Las columnas de rendimientos estaban vacías; se calcularon desde precio e índice.")

    if len(datos) < 3:
        raise ValueError(
            "Se requieren al menos tres observaciones numéricas. "
            "Complete las columnas de rendimientos o las columnas de precio e índice."
        )

    # Beta: MINSUR (y) explicado por el rendimiento del mercado (X).
    X = datos[[COLUMNA_MERCADO]]
    y = datos[COLUMNA_MINSUR]
    X_entrenamiento, X_prueba, y_entrenamiento, y_prueba = train_test_split(
        X, y, test_size=0.20, random_state=42
    )

    modelo = LinearRegression()
    modelo.fit(X_entrenamiento, y_entrenamiento)
    predicciones_prueba = modelo.predict(X_prueba)
    beta = modelo.coef_[0]
    alfa = modelo.intercept_

    print(f"Observaciones válidas: {len(datos)}")
    print(f"Ecuación: Rendimiento MINSURI1 = {beta:.6f} * Rendimiento mercado + {alfa:.6f}")
    print(f"Beta: {beta:.6f}")
    print(f"R² en prueba: {r2_score(y_prueba, predicciones_prueba):.4f}")
    print(f"MAE en prueba: {mean_absolute_error(y_prueba, predicciones_prueba):.6f}")
    print(f"RMSE en prueba: {mean_squared_error(y_prueba, predicciones_prueba) ** 0.5:.6f}")

    # Se ordena X para dibujar la línea de ajuste correctamente.
    X_ordenado = X.sort_values(by=COLUMNA_MERCADO)
    predicciones = modelo.predict(X_ordenado)

    plt.figure(figsize=(9, 6))
    plt.scatter(X, y, color="royalblue", alpha=0.7, label="Datos históricos")
    plt.plot(
        X_ordenado,
        predicciones,
        color="crimson",
        linewidth=2,
        label=f"Regresión lineal (beta = {beta:.3f})",
    )
    plt.xlabel("Rendimiento mercado")
    plt.ylabel("Rendimiento MINSURI1")
    plt.title("Regresión lineal: beta de MINSURI1 respecto al mercado")
    plt.legend()
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
