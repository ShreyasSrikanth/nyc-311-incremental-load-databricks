#==================================================
# Run the full pipeline for one source
#==================================================
from datetime import datetime, timedelta, timezone
from common_utils.create_tables import create_tables
from common_utils.extract_data import extract_data
from common_utils.get_watermark import get_watermark
from common_utils.merge_data import merge_data
from common_utils.save_audit_log import save_audit_log
from common_utils.save_watermark import save_watermark


def run_pipeline(source, api_token=None, end_time=None):
    started_at = datetime.now(timezone.utc)

    #==================================================
    # Step 1: Make sure the tables exist
    #==================================================
    create_tables(source)

    #==================================================
    # Step 2: Read the watermark (where we stopped last time)
    #==================================================
    old_watermark = get_watermark(source)

    #==================================================
    # Step 3: Decide where to start
    # First run  = a few days back, and only the first 1,000 rows
    # Later runs = 5 minutes before the watermark, and all rows after it
    #==================================================
    if old_watermark is None:
        start_time = started_at - timedelta(days=source["start_days_back"])
        max_rows = source["first_load_rows"]
    else:
        start_time = old_watermark - timedelta(minutes=source["overlap_minutes"])
        max_rows = None

    #==================================================
    # Step 4: Get the rows, save them, then move the watermark
    # The watermark is last, so it moves only if the rows were saved
    #==================================================
    try:
        rows = extract_data(source, start_time, end_time, max_rows, api_token)
        rows_inserted, rows_updated = merge_data(source, rows)
        save_watermark(source, rows)

    #==================================================
    # Step 5: If anything failed, log it and show the error
    #==================================================
    except Exception as error:
        save_audit_log(source, "FAILED", started_at, old_watermark, error=str(error))
        raise

    #==================================================
    # Step 6: If everything worked, log it
    #==================================================
    save_audit_log(source, "SUCCESS", started_at, old_watermark,
                   len(rows), rows_inserted, rows_updated)

    return {"read": len(rows), "inserted": rows_inserted, "updated": rows_updated}