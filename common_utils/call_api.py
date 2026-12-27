#==================================================
# Call the API once and return the rows
# If the call fails, wait a little and try again
#==================================================
import time
import requests


def call_api(source, params, api_token=None):

    #==================================================
    # Step 1: Add the token, if we have one
    #==================================================
    headers = {}
    if api_token:
        headers["X-App-Token"] = api_token

    #==================================================
    # Step 2: Call the API, up to max_tries times
    #==================================================
    max_tries = source["max_tries"]

    for try_number in range(1, max_tries + 1):
        try:
            response = requests.get(source["url"], params=params, headers=headers, timeout=60)
            response.raise_for_status()    # stops here if the API returned an error
            return response.json()

        #==================================================
        # Step 3: If it failed, wait 2s, then 4s, then 6s...
        #         After the last try, give up and show the error
        #==================================================
        except requests.RequestException as error:
            print(f"  Try {try_number} of {max_tries} failed: {error}")
            if try_number == max_tries:
                raise
            time.sleep(try_number * 2)