import matplotlib.pyplot as plt
import pandas as pd
from sklearn.linear_model import LinearRegression

# 1. Excel jeho oñehenói
ruta = r"C:\Users\USER\Downloads\Minsur_IGBVL_Beta_1995_2025_CORREGIDO.xlsx"
df = pd.read_excel(ruta, sheet_name="Beta 1995-2025")

# 2. Rendimientos recalculados precio ha índice rehegua (.pct_change())
df["Rendimiento MINSURI1"] = df["Precio cierre MINSURI1 (PEN)"].pct_change()
df["Rendimiento mercado"] = df["Índice mercado"].pct_change()

# 3. Mombogue NaN peteĩha (diciembre 2015 ojeiporu base-ramo)
df_limpio = df.dropna(subset=["Rendimiento mercado", "Rendimiento MINSURI1"])

# 4. Variables regresión-pe guarã
X = df_limpio[["Rendimiento mercado"]]  # Mercado (X)
y = df_limpio["Rendimiento MINSURI1"]  # MINSURI1 (y)

# 5. Modelo mohenda
modelo = LinearRegression()
modelo.fit(X, y)

beta = modelo.coef_[0]
alfa = modelo.intercept_
r2 = modelo.score(X, y)

print(f"--- RESULTADOS OFICIALES PLANTILLA ---")
print(f"Beta de MINSURI1 (β): {beta:.6f}")
print(f"Alfa (α): {alfa:.6f}")
print(f"R²: {r2:.6f}")

# 6. Ta'anga rechauka (Grafico)
plt.figure(figsize=(9, 5))
plt.scatter(
    X * 100,
    y * 100,
    color="#1f77b4",
    alpha=0.6,
    label="Rendimiento mensual (2016-2025)",
)
plt.plot(
    X * 100,
    modelo.predict(X) * 100,
    color="red",
    linewidth=2,
    label=f"Regresión: Beta = {beta:.4f} (R² = {r2:.2%})",
)

plt.xlabel("Rendimiento del Mercado (%)")
plt.ylabel("Rendimiento MINSURI1 (%)")
plt.title("Cálculo Beta MINSURI1 vs Mercado General BVL (2016-2025)")
plt.legend()
plt.grid(True, linestyle="--", alpha=0.5)
plt.show()