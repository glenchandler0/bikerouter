import requests
import pandas as pd

GBFS_URL = "https://gbfs.citibikenyc.com/gbfs/2.3/gbfs.json"

class GBFSHandler:
    def __init__(self):
        discovery = requests.get(GBFS_URL, timeout=10).json()    

        # Convert the list of feed objects into a {name: url} lookup dictionary
        # Note: For GBFS v3.0+, use discovery["data"]["feeds"] instead of ["en"]
        feed_map = {f["name"]: f["url"] for f in discovery["data"]["en"]["feeds"]}

        self.sys_info_url = feed_map.get("system_information")
        self.station_info_url = feed_map.get("station_information")
        self.status_url = feed_map.get("station_status")

        # TODO: Check status code

    # TODO:
    # - Qualifiers will be handled later, like region, etc
    # - Will be part of general cleaning and refinement step

    def get_station_info(self):
        station_info_raw = requests.get(self.station_info_url, timeout=10).json()

        return station_info_raw['data']['stations']

    def get_station_status(self):
        station_status_raw = requests.get(self.status_url, timeout=10).json()

        return station_status_raw['data']['stations']