#==================================================
# Save the new watermark, so the next run knows where to start
#==================================================
from common_utils.spark_session import spark


def save_watermark(source, rows):

    #==================================================
    # Step 1: If there are no rows, keep the old watermark
    #==================================================
    if len(rows) == 0:
        return

    #==================================================
    # Step 2: Find the newest update time in the rows we loaded
    #==================================================
    newest_time = max(row["source_updated_at"] for row in rows)

    #==================================================
    # Step 3: Save it. It can only move forward, never back
    #==================================================
    spark.sql(f"""
        MERGE INTO {source['schema']}.watermark AS old
        USING (
            SELECT '{source['name']}' AS source_name,
                   to_timestamp('{newest_time}') AS last_watermark,
                   current_timestamp() AS updated_at
        ) AS new
        ON old.source_name = new.source_name
        WHEN MATCHED AND new.last_watermark > old.last_watermark THEN UPDATE SET *
        WHEN NOT MATCHED THEN INSERT *
    """)