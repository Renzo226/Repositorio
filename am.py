import pandas as pd
import prueba_numpy as np

data = {
    "nombre": ["Ana", "Luis", "Carlos", "Maria", "Jose"],
    "edad": [23, 35, 45, 28, 35],
    "pais": ["Peru", "Chile", "Peru", "Peru", "Chile"],
    "ventas": [100, 200, 150, 80, 120]
}

df_clientes = pd.DataFrame({
    "nombre": ["Ana", "Luis", "Carlos", "Maria", "Jose"],
    "segmento": ["A", "B", "A", "B", "C"]
})

df = pd.DataFrame(data)

df1=df [["nombre", "edad"]] 
df2=df [df["edad"]>30]
df3=df [(df["ventas"]>90) & (df["pais"]=="Peru")]
df4=df.groupby("pais")["ventas"].sum()
df5=df.groupby("pais")["pais"].count()
df6=df.groupby("pais")["ventas"].mean()
df["ventas_igv"]=df["ventas"]*1.18
df["categoria"]=np.where(df["ventas"]>150,"alto","bajo")
df9=df.merge(df_clientes,on="nombre", how="left")
df10=df.sort_values("ventas", ascending=False).head(1)
df11=df[df["edad"]>30].groupby("pais")["ventas"].sum()
print(df11)
##print(dir(pd.Series))



# SELECT pais, SUM(ventas)
# FROM tabla
# WHERE edad > 30
# # GROUP BY pais;