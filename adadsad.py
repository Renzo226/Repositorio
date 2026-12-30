import pandas as pd
import prueba_numpy as np

data = {
    "cliente": ["Ana", "Luis", "Carlos", "Maria", "Jose", "Ana", None],
    "pais": ["Peru", "Chile", "Peru", None, "Chile", "Peru", "Peru"],
    "ventas": [100, 200, None, 80, 120, 300, 50],
    "fecha": ["2026-03-01", "2026-03-02", "2026-03-02", "2026-03-03", None, "2026-03-03", "2026-03-03"]
}

df = pd.DataFrame(data)
df=df.dropna(subset=["cliente"])
df=df.fillna({"ventas":0,"pais":"Desconocido"})
df["fecha"]=pd.to_datetime(df["fecha"])
df1=df.groupby("fecha")["ventas"].sum()
df2=df.groupby("pais").agg(total_ventas=("ventas","sum"),
                           clientes_unicos=("cliente","nunique")).reset_index
df3=df['cliente'].value_counts()[df['cliente'].value_counts() > 1]
condiciones=()

df["clasificacion"]=np.select(
    [df["ventas"]>200,
    df["ventas"]>100],
    ["alto",
     "medio",
    ],
default="bajo"
)

df5=df.groupby("pais").agg({
    "ventas": "sum",
    "cliente": "nunique"
})

df4=df.loc[df.groupby('pais')['ventas'].idxmax()]
print(df2)
print(df5)