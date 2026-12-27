#==================================================
# Get the API token from Databricks Secrets
# The token is optional, so if it is not there we carry on
#==================================================
def get_api_token(dbutils, source):
    try:
        return dbutils.secrets.get(source["secret_scope"], source["secret_key"])
    except Exception:
        print("No token found in Databricks Secrets, carrying on without it")
        return None