#==================================================
# Save the rows into the Delta table
# New rows are inserted, changed rows are updated
#==================================================
from pyspark.sql.functions import current_timestamp, lit, to_timestamp
from common_utils.spark_session import spark


def merge_data(source, rows):

    #==================================================
    # Step 1: If there are no rows, there is nothing to do
    #==================================================
    if len(rows) == 0:
        return 0, 0

    table_name = f"{source['schema']}.{source['table']}"
    key_column = source["key"]

    #==================================================
    # Step 2: Remove repeated rows
    # Rows come oldest first, so the newest one is kept for each key
    #==================================================
    newest_rows = {}
    for row in rows:
        key_value = row[key_column]
        newest_rows[key_value] = row

    #==================================================
    # Step 3: Turn the rows into a Spark DataFrame
    #==================================================
    column_names = source["columns"] + ["source_created_at", "source_updated_at"]
    df_schema = ", ".join(f"{column} STRING" for column in column_names)
    df = spark.createDataFrame(list(newest_rows.values()), df_schema)

    #==================================================
    # Step 4: Turn the text dates into real timestamps,
    #         then add where the data came from and when we loaded it
    #==================================================
    df = df.withColumn("source_created_at", to_timestamp("source_created_at"))
    df = df.withColumn("source_updated_at", to_timestamp("source_updated_at"))
    df = df.withColumn("source_name", lit(source["name"]))
    df = df.withColumn("ingested_at", current_timestamp())
    df.createOrReplaceTempView("new_data")

    #==================================================
    # Step 5: MERGE into the table
    # Same key and newer data = update
    # New key                 = insert
    # Same key and same data  = ignore
    #==================================================
    merge_result = spark.sql(f"""
        MERGE INTO {table_name} AS old
        USING new_data AS new
        ON old.{key_column} = new.{key_column}
        WHEN MATCHED AND new.source_updated_at > old.source_updated_at THEN UPDATE SET *
        WHEN NOT MATCHED THEN INSERT *
    """).first()

    return merge_result["num_inserted_rows"], merge_result["num_updated_rows"]