import pandas as pd
import prueba_numpy as np
import re

# =========================
# INPUTS
# =========================
def to_float(x):
    if isinstance(x, str):
        x = x.replace(",", ".")
    return float(x)

H = to_float(input("# Alto etiqueta (mm): "))
W = to_float(input("# Ancho etiqueta (mm): "))
B = to_float(input("# Ancho banda (mm): "))

# Z disponibles
Z_input = input("Ingrese los Z disponibles (ej: 60,80;96 120): ")
Z_range = sorted(list(set([int(z) for z in re.split(r"[,\s;]+", Z_input) if z.strip() != ""])))

# Rangos
nv_range = range(1, 11)
nh_range = range(1, 11)

# =========================
# CÁLCULO
# =========================
rows = []

for Z in Z_range:
    desarrollo = Z * 3.175

    for nv in nv_range:
        gv = (desarrollo / nv) - H

        for nh in nh_range:
            gl = (B / nh) - W

            # 🔴 Filtro físico
            if gv < 0 or gl < 0:
                continue

            # 🔴 Restricciones reales
            if nv < 2 or nh < 2:
                continue

            if gv < 3 or gv > 6:
                continue

            if gl < 3 or gl > 6:
                continue

            # Desperdicio
            desperdicio_long = desarrollo - nv * (H + gv)
            desperdicio_ancho = B - nh * (W + gl)
            desperdicio_total = desperdicio_long + desperdicio_ancho

            if desperdicio_total < 0:
                continue

            # Objetivo
            etiquetas = nv * nh

            # Penalización de gap (acercarse a 3 mm)
            penal_gap = (gv - 3)**2 + (gl - 3)**2

            rows.append([
                Z, desarrollo, nv, gv, nh, gl,
                desperdicio_total, etiquetas, penal_gap
            ])

# =========================
# DATAFRAME
# =========================
if len(rows) == 0:
    print("\n❌ No se encontraron soluciones válidas con las restricciones dadas.")
    exit()

df = pd.DataFrame(rows, columns=[
    "Z", "Desarrollo", "n_v", "Gap_v",
    "n_h", "Gap_h", "Desperdicio",
    "Etiquetas", "Penal_gap"
])

# =========================
# OPTIMIZACIÓN (CLAVE)
# =========================
resultado = df.sort_values(
    by=["Etiquetas", "Desperdicio", "Penal_gap"],
    ascending=[False, True, True]
).head(10)

# =========================
# RESULTADOS
# =========================
print("\n🔝 MEJORES OPCIONES:\n")
print(resultado)

# Mejor solución
mejor = resultado.iloc[0]


Etiquetas_totales=(int(mejor['Etiquetas'])*1000*850)/mejor['Desarrollo']

print("\n✅ MEJOR CONFIGURACIÓN:\n")
print("Z Disponibles:",Z_range)
print("Medida Avance:",H)
print("Medida Ancho:",W)
print(f"Z Optimo: {int(mejor['Z'])}")
print(f"Desarrollo Z: {mejor['Desarrollo']:.2f}")
print(f"Separación de Avance: {mejor['Gap_v']:.2f} mm")
print(f"Cavidades al Avance: {int(mejor['n_v'])}")
print(f"Cavidades en Columnas: {int(mejor['n_h'])}")
print(f"Separación de Columnas: {mejor['Gap_h']:.2f} mm")
print(f"Etiquetas por vuelta: {int(mejor['Etiquetas'])}")
print(f"Etiquetas por 1000 mt lineales: {Etiquetas_totales:.2f}")
print(f"Desperdicio total: {mejor['Desperdicio']:.4f} mm")