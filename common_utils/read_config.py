#==================================================
# Read src/config/sources.json and return the sources to load
#==================================================
import json
from pathlib import Path

project_folder = Path(__file__).parent.parent
config_file = project_folder / "src" / "config" / "sources.json"


def read_config():

    #==================================================
    # Step 1: Open the config file
    #==================================================
    with open(config_file) as file:
        config = json.load(file)

    #==================================================
    # Step 2: For each source, start with the default settings,
    #         then add the source's own settings on top
    #==================================================
    active_sources = []

    for source in config["sources"]:
        settings = config["defaults"].copy()
        settings.update(source)

        #==================================================
        # Step 3: Keep the source only if it is switched on
        #==================================================
        if settings["active"]:
            active_sources.append(settings)

    return active_sources