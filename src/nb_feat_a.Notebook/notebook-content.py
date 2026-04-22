# Fabric notebook source

# METADATA ********************

# META {
# META   "kernel_info": {
# META     "name": "synapse_pyspark"
# META   },
# META   "dependencies": {
# META     "lakehouse": {
# META       "default_lakehouse": "e3702bc5-c099-42dd-859d-3fce53908f2b",
# META       "default_lakehouse_name": "lh_lakehouse",
# META       "default_lakehouse_workspace_id": "5d0e95d9-bc4e-4058-b0fe-432f002e86ad",
# META       "known_lakehouses": [
# META         {
# META           "id": "e3702bc5-c099-42dd-859d-3fce53908f2b"
# META         }
# META       ]
# META     }
# META   }
# META }

# CELL ********************

spark.conf.set('spark.sql.caseSensitive', True)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# MAGIC %%sql
# MAGIC CREATE SCHEMA IF NOT EXISTS agg

# METADATA ********************

# META {
# META   "language": "sparksql",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

df = spark.sql("""
SELECT
    d.YearMonthShort,
    d.YearMonthNumber,
    SUM(s.Quantity * s.UnitPrice) AS SalesAmount
FROM bi.`Date` d
JOIN bi.Sales s ON s.OrderDate = d.`Date`
GROUP BY d.YearMonthShort, d.YearMonthNumber
""")

df.write.mode("overwrite").saveAsTable("agg.SalesByMonth")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

df = spark.sql("""
SELECT
    p.ProductName,
    SUM(s.Quantity * s.UnitPrice) AS SalesAmount
FROM bi.Product p
JOIN bi.Sales s ON s.ProductKey = p.ProductKey
GROUP BY p.ProductName
""")

df.write.mode("overwrite").saveAsTable("agg.SalesByProduct")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }
