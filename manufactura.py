from openpyxl import load_workbook
import pandas as pd
import matplotlib.pyplot as plt
import os

# ==========================================
# RUTA DEL EXCEL
# ==========================================
excel_path = r"C:\Users\USER\Documents\prueba\respuestas_velas_250.xlsx"

# ==========================================
# VALIDAR EXISTENCIA
# ==========================================
if not os.path.exists(excel_path):
    raise FileNotFoundError(
        f"No se encontró el archivo: {excel_path}"
    )

# ==========================================
# LEER EXCEL
# ==========================================
wb = load_workbook(excel_path)
ws = wb.active

data = ws.values
columns = next(data)

df = pd.DataFrame(data, columns=columns)

# ==========================================
# CONFIGURACIÓN GENERAL
# ==========================================
plt.rcParams["font.family"] = "DejaVu Sans"

# Carpeta salida
output_dir = r"C:\Users\USER\Documents\prueba\graficos"
os.makedirs(output_dir, exist_ok=True)

files = []

# ==========================================
# FUNCIÓN GUARDAR
# ==========================================
def guardar_grafico(nombre):
    path = os.path.join(output_dir, nombre)
    plt.savefig(path, bbox_inches="tight")
    plt.close()
    files.append(path)

# ==========================================
# MOSTRAR COLUMNAS DETECTADAS
# ==========================================
print("\nColumnas encontradas:")
print(df.columns.tolist())

# ==========================================
# GRÁFICO 1
# Estado de ánimo
# ==========================================
if "Estado_Animo" in df.columns:

    plt.figure(figsize=(7,5))

    conteo = df["Estado_Animo"].value_counts()

    ax = conteo.plot(kind="bar")

    plt.title("Estado de ánimo al usar velas")
    plt.xlabel("Estado")
    plt.ylabel("Cantidad")

    # Etiquetas
    for container in ax.containers:
        ax.bar_label(container)

    guardar_grafico("grafico_estado_animo.png")

# ==========================================
# GRÁFICO 2
# Familia olfativa
# ==========================================
if "Familia_Olfativa" in df.columns:

    plt.figure(figsize=(7,5))

    valores = df["Familia_Olfativa"].value_counts()

    valores.plot(
        kind="pie",
        autopct=lambda p:
        f'{p:.1f}%\n({int(p*sum(valores)/100)})'
    )

    plt.title("Familia olfativa preferida")
    plt.ylabel("")

    guardar_grafico("grafico_familia_olfativa.png")

# ==========================================
# GRÁFICO 3
# Factor de compra
# ==========================================
if "Factor_Compra" in df.columns:

    plt.figure(figsize=(7,5))

    conteo = df["Factor_Compra"].value_counts()

    ax = conteo.plot(kind="bar")

    plt.title("Factor principal de compra")
    plt.xlabel("Factor")
    plt.ylabel("Cantidad")

    for container in ax.containers:
        ax.bar_label(container)

    guardar_grafico("grafico_factor_compra.png")

# ==========================================
# GRÁFICO 4
# Frecuencia de uso
# ==========================================
if "Frecuencia_Uso" in df.columns:

    plt.figure(figsize=(7,5))

    conteo = df["Frecuencia_Uso"].value_counts()

    ax = conteo.plot(kind="bar")

    plt.title("Frecuencia de uso")
    plt.xlabel("Frecuencia")
    plt.ylabel("Cantidad")

    for container in ax.containers:
        ax.bar_label(container)

    guardar_grafico("grafico_frecuencia_uso.png")

# ==========================================
# GRÁFICO 5
# Importancia cera natural
# ==========================================
if "Importancia_Cera_Natural" in df.columns:

    plt.figure(figsize=(7,5))

    serie = pd.to_numeric(
        df["Importancia_Cera_Natural"],
        errors="coerce"
    )

    conteo = serie.value_counts().sort_index()

    ax = conteo.plot(
        kind="line",
        marker="o"
    )

    plt.title("Importancia de la cera natural")
    plt.xlabel("Nivel")
    plt.ylabel("Cantidad")

    # Etiquetas en puntos
    for x, y in zip(conteo.index, conteo.values):
        plt.text(x, y, str(y))

    guardar_grafico("grafico_cera_natural.png")

# ==========================================
# RESULTADOS
# ==========================================
print("\nGráficos generados:")

for f in files:
    print(f)