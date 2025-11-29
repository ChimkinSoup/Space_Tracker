from pathlib import Path
from skyfield.api import Loader
import time

def loadSatellite(url, fileName):

    # Ensuring data folder exists
    BASE_DIRECTORY = Path(__file__).parent.parent
    DATA_FOLDER = BASE_DIRECTORY / "cached_locations"

    if not DATA_FOLDER.exists():
        DATA_FOLDER.mkdir(parents=True, exist_ok=True)

    # Refreshing TLE data every 3 days

    load = Loader(DATA_FOLDER)
    needsReload = True 

    if (DATA_FOLDER / fileName).exists():
        fileAge = time.time() - (DATA_FOLDER / fileName).stat().st_mtime
        if fileAge < 259200:
            needsReload = False
    
    if needsReload:
        load.tle_file(url, filename = fileName, reload=True)



