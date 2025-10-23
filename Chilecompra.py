import requests
import pandas as pd
import sqlite3

API_KEY = "6C6E5A55-42DB-4CCC-A42B-41A199B7863E"
CODIGO_LICITACION = "1057498-42-LR25"  # tu ID de licitación

url = "https://api.mercadopublico.cl/servicios/v1/publico/licitaciones.json"
params = {"codigo": CODIGO_LICITACION, "ticket": API_KEY}

try:
    r = requests.get(url, params=params, timeout=30)
    r.raise_for_status()
    data = r.json()

    # Verificar si hay listado
    if "Listado" in data and len(data["Listado"]) > 0:
        licitacion = data["Listado"][0]

        # Normalizar datos en un DataFrame
        df = pd.json_normalize(
            licitacion,
            sep="_",
            record_path=["Items", "Listado"] if "Items" in licitacion else None,
            meta=[
                "CodigoExterno",
                "Nombre",
                "MontoEstimado",
                "FechaCierre",
                "Estado",
                ["Comprador", "CodigoOrganismo"],
                ["Comprador", "NombreOrganismo"],
                ["Comprador", "RutUnidad"],
                ["Comprador", "CodigoUnidad"],
                ["Comprador", "NombreUnidad"],
                ["Comprador", "DireccionUnidad"],
                ["Comprador", "ComunaUnidad"],
                ["Comprador", "RegionUnidad"],
                ["Comprador", "RutUsuario"],
                ["Comprador", "CodigoUsuario"],
                ["Comprador", "NombreUsuario"],
                ["Comprador", "CargoUsuario"],
                ["Fechas", "FechaCreacion"],
                ["Fechas", "FechaCierre"],
                ["Fechas", "FechaAdjudicacion"],
                ["Fechas", "FechaEstimadaAdjudicacion"],
            ],
            errors='ignore'
        )

        print("DataFrame de la licitación:")
        print(df.head())

        # Guardar en SQLite
        conn = sqlite3.connect("licitaciones.db")
        df.to_sql("licitaciones", conn, if_exists="replace", index=False)
        conn.close()
        print("\nDatos guardados en licitaciones.db correctamente.")

    else:
        print("No se encontró información para la licitación:", CODIGO_LICITACION)

except requests.exceptions.RequestException as e:
    print("Error al consultar la API:", e)
