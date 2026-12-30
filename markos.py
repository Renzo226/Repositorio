import pandas as pd
import prueba_numpy as np

# =========================
# INPUTS
# =========================
H = float(input("# alto etiqueta (mm):"))   # alto etiqueta (mm)
W = float(input("# ancho etiqueta (mm):"))   # ancho etiqueta (mm)
B = float(input("# ancho banda (mm):"))  # ancho banda (mm)

# Rangos técnicos
GV_MIN, GV_MAX = 2, 4
GL_MIN, GL_MAX = 2, 4

# Rango de búsqueda
Z_input = input("Ingrese los Z disponibles separados por coma (ej: 60,80,96,120): ")
Z_range = [int(z.strip()) for z in Z_input.split(",")]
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
            
            # Desperdicios
            desperdicio_long = desarrollo - nv * (H + gv)
            desperdicio_ancho = B - nh * (W + gl)
            desperdicio_total = desperdicio_long + desperdicio_ancho
            
            # Validaciones
            gv_ok = GV_MIN <= gv <= GV_MAX
            gl_ok = GL_MIN <= gl <= GL_MAX
            desperdicio_ok = desperdicio_total >= 0
            
            estado = "NO"
            if gv_ok and gl_ok and desperdicio_ok:
                estado = "OPTIMO"
            elif desperdicio_ok:
                estado = "PARCIAL"
            
            rows.append([
                Z, desarrollo, nv, gv, nh, gl,
                desperdicio_total, estado
            ])

# Crear DataFrame
df = pd.DataFrame(rows, columns=[
    "Z", "Desarrollo", "n_v", "Gap_v",
    "n_h", "Gap_h", "Desperdicio", "Estado"
])

# =========================
# FILTRADO FINAL
# =========================

# 1. Priorizar óptimos
optimos = df[df["Estado"] == "OPTIMO"]

if not optimos.empty:
    resultado = optimos.sort_values(by="Desperdicio").head(10)
else:
    # 2. Si no hay óptimos → usar parciales
    parciales = df[df["Estado"] == "PARCIAL"]
    resultado = parciales.sort_values(by="Desperdicio").head(10)

# =========================
# RESULTADO
# =========================
print("\nMEJORES OPCIONES:\n")
print(resultado)

# =========================
# OPCIONAL: MEJOR SOLUCIÓN
# =========================
mejor = resultado.iloc[0]

print("\nMEJOR CONFIGURACIÓN:\n")
print(f"Z: {mejor['Z']}")
print(f"Repeticiones vertical: {mejor['n_v']}")
print(f"Repeticiones horizontal: {mejor['n_h']}")
print(f"Gap vertical: {mejor['Gap_v']:.2f} mm")
print(f"Gap lateral: {mejor['Gap_h']:.2f} mm")
print(f"Desperdicio total: {mejor['Desperdicio']:.2f} mm")
print(f"Etiquetas por vuelta: {int(mejor['n_v'] * mejor['n_h'])}")