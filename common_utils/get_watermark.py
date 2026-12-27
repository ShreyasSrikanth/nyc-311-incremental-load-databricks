#==================================================
# Read the watermark: the newest time we have already loaded
#==================================================
from datetime import datetime, timezone
from common_utils.spark_session import spark


def get_watermark(source):

    #==================================================
    # Step 1: Look for this source in the watermark table
    #==================================================
    row = spark.sql(f"""
        SELECT date_format(last_watermark, 'yyyy-MM-dd HH:mm:ss.SSS') AS last_watermark
        FROM {source['schema']}.watermark
        WHERE source_name = '{source['name']}'
    """).first()

    #==================================================
    # Step 2: Nothing found means this is the first run
    #==================================================
    if row is None:
        return None

    #==================================================
    # Step 3: Turn the text into a date and time, in UTC
    #==================================================
    watermark = datetime.fromisoformat(row["last_watermark"])
    return watermark.replace(tzinfo=timezone.utc)