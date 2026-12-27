#==================================================
# Get all the new and changed rows from the API, page by page
#==================================================
from common_utils.call_api import call_api

API_TIME_FORMAT = "%Y-%m-%dT%H:%M:%S"


def extract_data(source, start_time, end_time=None, max_rows=None, api_token=None):

    #==================================================
    # Step 1: Choose the columns
    # The two system columns get simpler names
    #==================================================
    columns = source["columns"] + [
        ":created_at AS source_created_at",
        ":updated_at AS source_updated_at",
    ]

    #==================================================
    # Step 2: Choose the rows
    # Only rows changed since start_time (end_time is used only in the tests)
    #==================================================
    row_filter = f":updated_at >= '{start_time.strftime(API_TIME_FORMAT)}'"
    if end_time:
        row_filter += f" AND :updated_at < '{end_time.strftime(API_TIME_FORMAT)}'"

    #==================================================
    # Step 3: Get one page at a time
    #==================================================
    page_size = source["page_size"]
    all_rows = []

    while True:
        params = {
            "$select": ", ".join(columns),
            "$where": row_filter,
            "$order": ":updated_at, :id",
            "$limit": page_size,
            "$offset": len(all_rows),    # skip the rows we already have
        }
        page_rows = call_api(source, params, api_token)
        all_rows.extend(page_rows)
        print(f"  Got {len(page_rows)} rows, {len(all_rows)} in total")

        #==================================================
        # Step 4: Stop when we have enough rows (first run only)
        #==================================================
        if max_rows and len(all_rows) >= max_rows:
            return all_rows[:max_rows]

        #==================================================
        # Step 5: Stop at the last page (a page that is not full)
        #==================================================
        if len(page_rows) < page_size:
            return all_rows