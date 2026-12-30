import pandas as pd
import prueba_numpy as np
import re
import tkinter as tk
from tkinter import messagebox, ttk

# =========================
# FUNCIÓN PRINCIPAL
# =========================
def calcular():
    try:
        H = float(entry_alto.get().replace(",", "."))
        W = float(entry_ancho.get().replace(",", "."))
        B = float(entry_banda.get().replace(",", "."))

        Z_input = entry_z.get()
        Z_range = sorted(list(set([
            int(z) for z in re.split(r"[,\s;]+", Z_input) if z.strip() != ""
        ])))

        rows = []

        for Z in Z_range:
            desarrollo = Z * 3.175

            for nv in range(1, 11):
                gv = (desarrollo / nv) - H

                for nh in range(1, 11):
                    gl = (B / nh) - W

                    if gv < 0 or gl < 0:
                        continue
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

        if len(rows) == 0:
            messagebox.showwarning("Resultado", "No hay soluciones válidas")
            return

        df = pd.DataFrame(rows, columns=[
            "Z", "Desarrollo", "n_v", "Gap_v",
            "n_h", "Gap_h", "Desperdicio",
            "Etiquetas", "Penal_gap"
        ])

        resultado = df.sort_values(
            by=["Etiquetas", "Desperdicio", "Penal_gap"],
            ascending=[False, True, True]
        ).head(10)

        # Limpiar tabla
        for row in tree.get_children():
            tree.delete(row)

        for _, row in resultado.iterrows():
            tree.insert("", "end", values=list(row.round(2)))

        mejor = resultado.iloc[0]

        mm_totales = 1_000_000
        etiquetas_totales = (mm_totales / mejor['Desarrollo']) * int(mejor['Etiquetas'])

        resumen.set(
            f"Z óptimo: {int(mejor['Z'])} | "
            f"Etiquetas/vuelta: {int(mejor['Etiquetas'])} | "
            f"Etiquetas x 1000m: {etiquetas_totales:.0f}"
        )

    except Exception as e:
        messagebox.showerror("Error", str(e))


# =========================
# INTERFAZ
# =========================
root = tk.Tk()
root.title("Optimizador de Etiquetas")
root.geometry("900x500")

frame_inputs = tk.Frame(root)
frame_inputs.pack(pady=10)

tk.Label(frame_inputs, text="Alto (mm)").grid(row=0, column=0)
entry_alto = tk.Entry(frame_inputs)
entry_alto.grid(row=0, column=1)

tk.Label(frame_inputs, text="Ancho (mm)").grid(row=0, column=2)
entry_ancho = tk.Entry(frame_inputs)
entry_ancho.grid(row=0, column=3)

tk.Label(frame_inputs, text="Banda (mm)").grid(row=0, column=4)
entry_banda = tk.Entry(frame_inputs)
entry_banda.grid(row=0, column=5)

tk.Label(frame_inputs, text="Z disponibles").grid(row=1, column=0)
entry_z = tk.Entry(frame_inputs, width=40)
entry_z.grid(row=1, column=1, columnspan=3)

btn = tk.Button(frame_inputs, text="Calcular", command=calcular)
btn.grid(row=1, column=4)

# Tabla
columns = ["Z", "Desarrollo", "n_v", "Gap_v", "n_h", "Gap_h", "Desperdicio", "Etiquetas", "Penal_gap"]

tree = ttk.Treeview(root, columns=columns, show="headings")
for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=90)

tree.pack(expand=True, fill="both", padx=10, pady=10)

# Resumen
resumen = tk.StringVar()
label_resumen = tk.Label(root, textvariable=resumen, font=("Arial", 12, "bold"))
label_resumen.pack(pady=10)

root.mainloop()