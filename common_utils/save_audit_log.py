#==================================================
# Save one row about this run in the audit table
#==================================================
from datetime import datetime, timezone
from common_utils.get_watermark import get_watermark
from common_utils.spark_session import spark


def save_audit_log(source, status, started_at, old_watermark,
                   rows_read=0, rows_inserted=0, rows_updated=0, error=None):

    #==================================================
    # Step 1: Collect the details of this run
    #==================================================
    audit_table = f"{source['schema']}.pipeline_audit"
    finished_at = datetime.now(timezone.utc)
    new_watermark = get_watermark(source)

    audit_row = (source["name"], status, started_at, finished_at,
                 old_watermark, new_watermark,
                 rows_read, rows_inserted, rows_updated, error)

    #==================================================
    # Step 2: Add the row to the audit table
    #==================================================
    audit_schema = spark.table(audit_table).schema
    df = spark.createDataFrame([audit_row], audit_schema)
    df.write.format("delta").mode("append").saveAsTable(audit_table)

    #==================================================
    # Step 3: Print a short summary
    #==================================================
    print(f"{status}: read {rows_read}, inserted {rows_inserted}, updated {rows_updated}")
    print(f"Watermark: {old_watermark} -> {new_watermark}")