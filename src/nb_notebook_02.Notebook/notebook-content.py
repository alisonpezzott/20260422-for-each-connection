# Fabric notebook source

# METADATA ********************

# META {
# META   "kernel_info": {
# META     "name": "jupyter",
# META     "jupyter_kernel_name": "python3.12"
# META   },
# META   "dependencies": {
# META     "lakehouse": {
# META       "default_lakehouse": "d8bf1104-757e-4a6d-9fb4-69fd706e8c97",
# META       "default_lakehouse_name": "lh_lakehouse_02",
# META       "default_lakehouse_workspace_id": "5d0e95d9-bc4e-4058-b0fe-432f002e86ad",
# META       "known_lakehouses": [
# META         {
# META           "id": "d8bf1104-757e-4a6d-9fb4-69fd706e8c97"
# META         }
# META       ]
# META     }
# META   }
# META }

# CELL ********************

import requests
import json
import notebookutils
import pandas as pd

def get_fabric_sql_connections(prefix):
    try:
        # 1. Autenticação e Requisição
        token = notebookutils.credentials.getToken("pbi")
        url = "https://api.fabric.microsoft.com/v1/connections"
        headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
        
        response = requests.get(url, headers=headers)
        response.raise_for_status() # Lança erro se o status for 4xx ou 5xx
        
        connections = response.json().get("value", [])
        if not connections:
            return pd.DataFrame(), "Nenhuma conexão encontrada na conta."

        # 2. Transformação inicial
        df = pd.json_normalize(connections)

        # 3. Filtragem mais flexível (Case Insensitive e Tipo SQL)
        mask = (df["connectionDetails.type"].str.upper() == "SQL") & \
               (df["displayName"].str.startswith(prefix, na=False))
        
        df_filtered = df[mask].copy()

        if df_filtered.empty:
            return pd.DataFrame(), f"Nenhuma conexão SQL encontrada com o prefixo: {prefix}"

        # 4. Split e Limpeza do Path (Tratando "Server=xyz;Database=abc")
        # O str.replace limpa os prefixos caso eles existam na string
        path_split = df_filtered["connectionDetails.path"].str.split(";", expand=True)
        
        df_filtered["server"] = path_split[0].str.replace("Server=", "", case=False)
        df_filtered["database"] = path_split[1].str.replace("Database=", "", case=False) 

        # 5. Extrai a filial do nome da conexão
        df_filtered["filial"] = df_filtered["displayName"].str.removeprefix(prefix) 

        # 6. Seleção final e Renomeação
        df_final = df_filtered[["id", "displayName", "server", "database", "filial"]].rename(columns={
            "id": "connection_id",
            "displayName": "connection_name"
        })

        return df_final, "Sucesso"

    except Exception as e:
        return pd.DataFrame(), f"Erro inesperado: {str(e)}"

# Execução
df_result, message = get_fabric_sql_connections("FPA_")

if not df_result.empty:
    print(f"Status: {message}")
    display(df_result)
else:
    print(f"Atenção: {message}")



# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "jupyter_python"
# META }

# CELL ********************

from deltalake import write_deltalake

def write_to_lakehouse(schema_name, table_name, dataframe):
    
    path = f"/lakehouse/default/Tables/{schema_name}/{table_name}"

    if df_result.empty:
        print(f"O DataFrame está vazio. A tabela não será criada.")
    else:
        try:
            # Storage_options para contornar o erro 38 (Function not implemented)
            write_deltalake(
                path, 
                df_result.reset_index(drop=True), 
                mode="overwrite", 
                storage_options={
                    "allow_unsafe_rename": "true"
                }
            )
            print(f"Sucesso! Tabela '{schema_name}.{table_name}' salva em: {path}")
        except Exception as e:
            print(f"Erro ao salvar: {e}") 

# Execução
write_to_lakehouse("aux", "connections", df_result)


# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "jupyter_python"
# META }
