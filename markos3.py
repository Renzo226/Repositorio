import pandas as pd
import prueba_numpy as np
import re
import math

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

Z_input = input("Ingrese los Z disponibles (ej: 60,80;96 120): ")
Z_range = sorted(list(set([int(z) for z in re.split(r"[,\s;]+", Z_input) if z.strip() != ""])))

nv_range = range(1, 11)
nh_range = range(1, 11)

# =========================
# DIAGNÓSTICO
# =========================
def diagnostico(H, W, B, Z_range):
    razones = []

    # Ancho
    max_nh_posible = B / (W + 3)
    if max_nh_posible < 2:
        faltante = 2 * (W + 3) - B
        razones.append(f"❌ No es posible 2 columnas: falta ancho ≈ {faltante:.2f} mm")

    # Alto
    Z_max = max(Z_range)
    desarrollo_max = Z_max * 3.175
    max_nv_posible = desarrollo_max / (H + 3)

    if max_nv_posible < 2:
        faltante = 2 * (H + 3) - desarrollo_max
        razones.append(f"❌ No es posible 2 filas: falta desarrollo ≈ {faltante:.2f} mm")

    if len(razones) == 0:
        razones.append("❌ Restricciones de gap (3–6 mm) impiden solución")

    return razones

# =========================
# CÁLCULO NORMAL
# =========================
rows = []

for Z in Z_range:
    desarrollo = Z * 3.175

    for nv in nv_range:
        gv = (desarrollo / nv) - H

        for nh in nh_range:
            gl = (B / nh) - W

            # Filtro físico
            if gv < 0 or gl < 0:
                continue

            # Restricciones reales
            if nv < 2 or nh < 2:
                continue

            if gv < 3 or gv > 6:
                continue

            if gl < 3 or gl > 6:
                continue

            desperdicio_long = desarrollo - nv * (H + gv)
            desperdicio_ancho = B - nh * (W + gl)
            desperdicio_total = desperdicio_long + desperdicio_ancho

            if desperdicio_total < 0:
                continue

            etiquetas = nv * nh
            penal_gap = (gv - 3)**2 + (gl - 3)**2

            rows.append([
                Z, desarrollo, nv, gv, nh, gl,
                desperdicio_total, etiquetas, penal_gap
            ])

# =========================
# DECISIÓN
# =========================
if len(rows) == 0:

    print("\n⚠️ NO ES POSIBLE OPTIMIZAR\n")

    razones = diagnostico(H, W, B, Z_range)
    for r in razones:
        print(r)

    print("\n➡️ Modo forzado (1x1 válido)\n")

    # =========================
    # MODO FORZADO CORREGIDO
    # =========================
    candidatos = []

    for Z in Z_range:
        desarrollo = Z * 3.175

        gv = desarrollo - H
        gl = B - W

        # 🔴 FILTRO FÍSICO REAL
        if gv < 0 or gl < 0:
            continue

        desperdicio = gv + gl

        candidatos.append([
            Z, desarrollo, gv, gl, desperdicio
        ])

    # =========================
    # CASO CRÍTICO
    # =========================
    if len(candidatos) == 0:
        print("🚫 NI SIQUIERA ES POSIBLE 1 ETIQUETA\n")
        print("Motivo:")

        desarrollo_max = max(Z_range) * 3.175

        if desarrollo_max < H:
            faltante = H - desarrollo_max
            print(f"- Falta desarrollo: ≈ {faltante:.2f} mm")

            Z_min = math.ceil(H / 3.175)
            print(f"- Z mínimo requerido ≈ {Z_min}")

        if B < W:
            faltante = W - B
            print(f"- Falta ancho de banda: ≈ {faltante:.2f} mm")

        exit()

    df_forzado = pd.DataFrame(candidatos, columns=[
        "Z", "Desarrollo", "Gap_v", "Gap_h", "Desperdicio"
    ])

    # 🔥 CRITERIO CORRECTO
    df_forzado = df_forzado.sort_values(
        by=["Desperdicio", "Desarrollo"],
        ascending=[True, True]
    )

    print("🔝 OPCIONES FORZADAS:\n")
    print(df_forzado.head(10))

    mejor = df_forzado.iloc[0]

    print("\n✅ MEJOR CONFIGURACIÓN FORZADA:\n")
    print("Z Disponibles:", Z_range)
    print("Medida Avance:", H)
    print("Medida Ancho:", W)
    print(f"Z Optimo: {int(mejor['Z'])}")
    print(f"Desarrollo Z: {mejor['Desarrollo']:.2f}")
    print(f"Gap vertical: {mejor['Gap_v']:.2f} mm")
    print(f"Gap horizontal: {mejor['Gap_h']:.2f} mm")
    print("Etiquetas por vuelta: 1")

    Etiquetas_totales = (1 * 1000 * 850) / mejor['Desarrollo']
    print(f"Etiquetas por 1000 mt lineales: {Etiquetas_totales:.2f}")
    print(f"Desperdicio total: {mejor['Desperdicio']:.4f} mm")

else:
    df = pd.DataFrame(rows, columns=[
        "Z", "Desarrollo", "n_v", "Gap_v",
        "n_h", "Gap_h", "Desperdicio",
        "Etiquetas", "Penal_gap"
    ])

    resultado = df.sort_values(
        by=["Etiquetas", "Desperdicio", "Penal_gap"],
        ascending=[False, True, True]
    ).head(10)

    print("\n🔝 MEJORES OPCIONES:\n")
    print(resultado)

    mejor = resultado.iloc[0]

    print("\n✅ MEJOR CONFIGURACIÓN:\n")
    print("Z Disponibles:", Z_range)
    print("Medida Avance:", H)
    print("Medida Ancho:", W)
    print(f"Z Optimo: {int(mejor['Z'])}")
    print(f"Desarrollo Z: {mejor['Desarrollo']:.2f}")
    print(f"Separación de Avance: {mejor['Gap_v']:.2f} mm")
    print(f"Cavidades al Avance: {int(mejor['n_v'])}")
    print(f"Cavidades en Columnas: {int(mejor['n_h'])}")
    print(f"Separación de Columnas: {mejor['Gap_h']:.2f} mm")
    print(f"Etiquetas por vuelta: {int(mejor['Etiquetas'])}")

    Etiquetas_totales = (int(mejor['Etiquetas']) * 1000 * 850) / mejor['Desarrollo']
    print(f"Etiquetas por 1000 mt lineales: {Etiquetas_totales:.2f}")
    print(f"Desperdicio total: {mejor['Desperdicio']:.4f} mm")