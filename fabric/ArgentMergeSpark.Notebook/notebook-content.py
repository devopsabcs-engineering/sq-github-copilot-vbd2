# Fabric notebook source

# METADATA ********************

# META {
# META   "kernel_info": {
# META     "name": "synapse_pyspark"
# META   },
# META   "dependencies": {
# META     "lakehouse": {
# META       "default_lakehouse": "00000000-0000-0000-0000-000000000001",
# META       "default_lakehouse_name": "Urgence",
# META       "default_lakehouse_workspace_id": "00000000-0000-0000-0000-000000000002"
# META     }
# META   }
# META }

# MARKDOWN ********************

# # Repli : fusion du lot 2 en Spark SQL
#
# Utiliser seulement si la fusion pandas du notebook Preparation échoue dans Fabric (R22).
# Prérequis : la table `silver_urgence` contient le lot 1 et la vue `silver_lot2_staging`
# contient le lot 2 déjà contrôlé et dépersonnalisé, au même schéma.
#
# À valider en répétition (G11) : métadonnées et exécution dans Fabric.

# CELL ********************

# Comptes avant fusion, pour vérifier 112 insertions et 20 mises à jour.
before = spark.table("silver_urgence").count()
staging = spark.table("silver_lot2_staging")
print(before, staging.count())

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# MAGIC %%sql
# MAGIC MERGE INTO silver_urgence AS target
# MAGIC USING silver_lot2_staging AS source
# MAGIC ON target.visit_date = source.visit_date AND target.site_code = source.site_code
# MAGIC WHEN MATCHED AND source.row_version > target.row_version THEN UPDATE SET *
# MAGIC WHEN NOT MATCHED THEN INSERT *

# METADATA ********************

# META {
# META   "language": "sparksql",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# Argent complet après fusion : 728 jours pour 4 sites, grain unique.
after = spark.table("silver_urgence")
assert after.count() == 2912, after.count()
assert after.groupBy("visit_date", "site_code").count().filter("count > 1").count() == 0
assert after.filter("row_version = 2").count() == 20

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }
