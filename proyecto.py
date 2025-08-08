import requests
import pandas as pd
from sqlalchemy import create_engine
import urllib
import json
import os

# === 1. Parámetros del web service ===
url = "https://managerws.kontroltravel.com/utilidades/executeDBFunction"

headers = {
    "Authorization": "Basic VVNSX0FQSTpWZXJhbm9AMjAyMQ==",
    "Cookie": "ss-id=dUjhp7IxSeqUUQ07L2Tm; ss-pid=kKjsApioxavns6aQM96h; ss-opt=temp",
    "Content-Type": "application/json",
    "empr_empr": "133007",
    "sist_sist": "2",
    "app_adm": "IFTP_WS",
    "empr_codigo": "32602"
}

payload = {
    "NombreServicio": "Reporte ventas general V2",
    "Parametros": {
        "query_from": "2025-07-01",
        "query_to": "2025-07-31",
        "codEntidade": 32602,
        "estado": "T",
        "moneda": "Local"
    }
}

# === 2. Llamar al webservice y guardar archivo JSON ===
response = requests.post(url, headers=headers, json=payload)
response.raise_for_status()

json_data = response.json()

# Guardar a archivo .json
json_file_path = "reporte_ventas_julio2025.json"
with open(json_file_path, "w", encoding="utf-8") as f:
    json.dump(json_data, f, ensure_ascii=False, indent=4)

print(f"✅ Archivo JSON guardado en {json_file_path}")

# === 3. Leer el archivo JSON con pandas ===
with open(json_file_path, "r", encoding="utf-8") as f:
    saved_data = json.load(f)

data = saved_data["Respuesta"]

if not data:
    print("⚠️ El archivo JSON no contiene datos.")
    exit()

df = pd.DataFrame(data)
print("✅ Datos leídos desde archivo JSON:")
print(df.head())

# === 4. Conectar a SQL Server con SQLAlchemy ===

# Parámetros de conexión
server = '10.250.214.37'             # Cambiar por tu servidor
database = 'reportesidp'        # Nombre de la base de datos
table_name = 'stg_copilot_reporte_ventas'  # Tabla de destino

# Cadena de conexión con autenticación de Windows
params = urllib.parse.quote_plus(
    f"DRIVER={{ODBC Driver 17 for SQL Server}};"
    f"SERVER={server};"
    f"DATABASE={database};"
    f"Trusted_Connection=yes;"
)

engine = create_engine(f"mssql+pyodbc:///?odbc_connect={params}")

# === 5. Insertar a SQL Server ===


# Insertar los datos
df.to_sql(name=table_name, con=engine, if_exists='replace', index=False)

print(f"✅ {len(df)} registros insertados en '{table_name}' de la base '{database}'.")
