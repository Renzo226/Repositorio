
import pandas as pd
import pyodbc 
conn= pyodbc.connect(
    "DRIVER={SQL Server};"
    "SERVER=DESKTOP-20SHQE4;"
    "DATABASE=empresa;"
    "Trusted_Connection=yes;"    
)
query="select * from TB_UBIGEOS"

df=pd.read_sql(query,conn)
#df_ama=df[df["departamento"]=="AMAZONAS"].sort_values("id_ubigeo", ascending=False)
#print(df_ama)
#print(df.query("departamento=='AMAZONAS'"))
dir(pd)
# df["nn"]=df["ubigeo_inei"].sum()
# df["mm"]=df["ubigeo_inei"]*2
# print(df)
# df_suma=df.groupby(["departamento","provincia"])["departamento"].count() 
# print(df_suma)

# # df_suma.to_excel("resultado1.xlsx")

# df_null=df.isnull().sum()
# print(df_null)
help(dir)
