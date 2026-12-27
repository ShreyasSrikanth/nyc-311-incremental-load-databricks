#==================================================
# Create the three tables, if they do not exist yet
#==================================================
from common_utils.spark_session import spark


def create_tables(source):
    schema_name = source["schema"]
    table_name = source["table"]

    #==================================================
    # Step 1: Create the schema (bronze)
    #==================================================
    spark.sql(f"CREATE SCHEMA IF NOT EXISTS {schema_name}")

    #==================================================
    # Step 2: Create the data table
    # The column names come from the config file, for example:
    # unique_key STRING, created_date STRING, ...
    #==================================================
    data_columns = ", ".join(f"{column} STRING" for column in source["columns"])

    spark.sql(f"""
        CREATE TABLE IF NOT EXISTS {schema_name}.{table_name} (
            {data_columns},
            source_created_at TIMESTAMP,
            source_updated_at TIMESTAMP,
            source_name STRING,
            ingested_at TIMESTAMP
        ) USING DELTA
    """)

    #==================================================
    # Step 3: Create the watermark table
    # It remembers where we stopped last time
    #==================================================
    spark.sql(f"""
        CREATE TABLE IF NOT EXISTS {schema_name}.watermark (
            source_name STRING,
            last_watermark TIMESTAMP,
            updated_at TIMESTAMP
        ) USING DELTA
    """)

    #==================================================
    # Step 4: Create the audit table
    # It keeps one row for every run
    #==================================================
    spark.sql(f"""
        CREATE TABLE IF NOT EXISTS {schema_name}.pipeline_audit (
            source_name STRING,
            status STRING,
            started_at TIMESTAMP,
            finished_at TIMESTAMP,
            watermark_before TIMESTAMP,
            watermark_after TIMESTAMP,
            rows_read BIGINT,
            rows_inserted BIGINT,
            rows_updated BIGINT,
            error STRING
        ) USING DELTA
    """)