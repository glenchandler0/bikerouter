import requests
import pandas as pd

from db.connection import DBHandler

GBFS_URL = "https://gbfs.citibikenyc.com/gbfs/2.3/gbfs.json"

def old_method():
    discovery = requests.get(GBFS_URL, timeout=10).json()

    # Convert the list of feed objects into a {name: url} lookup dictionary
    # Note: For GBFS v3.0+, use discovery["data"]["feeds"] instead of ["en"]
    feed_map = {f["name"]: f["url"] for f in discovery["data"]["en"]["feeds"]}

    # Now access any endpoint safely by its standardized name
    sys_info_url = feed_map.get("system_information")
    station_info_url = feed_map.get("station_information")
    status_url = feed_map.get("station_status")

    if sys_info_url:
        sys_info = requests.get(sys_info_url, timeout=10).json()
        print("System Name:", sys_info["data"]["name"])

    if station_info_url:
        station_info = requests.get(station_info_url, timeout=10).json()
        station0 = station_info['data']['stations'][0]
        print("Test station info: ", station0)

    if status_url:
        status_info = requests.get(status_url, timeout=10).json()
        for station in status_info['data']['stations']:
            if(station['station_id'] == station0['station_id']):
                station0_status = station

        print(station0_status)

# Gets the 
def discover_feed(discovery_url):
    discovery = requests.get(discovery_url, timeout=10).json()

    feed_map = {f["name"]: f["url"] for f in discovery["data"]["en"]["feeds"]}

    return feed_map

# NOTE:
# - Eventually for an upsert, we will want to manually update
#   updated_at
# - Want to handle this normalizing stuff in its own class eventually
def clean_station_info(df):

    # How API names it vs how it is in DB
    column_mappings = {
        "station_id": "station_id",
        "name": "name",
        "short_name": "short_name",
        "lon": "longitude",
        "lat": "latitude",
        "region_id": "region_id",
        "capacity": "capacity",
        "rental_uris": "rental_uris",
        "is_charging": "is_charging",
        "create_at": "created_at",
        "updated_at": "updated_at",
    }

    df = df.rename(columns=column_mappings)
    df = df.astype(object).where(pd.notnull(df), None)
    df = df.drop_duplicates(subset=["station_id"], keep="last")
    
    records = df.to_dict(orient="records")

    return records

def main():
    feed_map = discover_feed(GBFS_URL)

    station_info_url = feed_map.get("station_information")
    station_info_raw = requests.get(station_info_url, timeout=10).json()
    station_info = pd.DataFrame(station_info_raw['data']['stations'])

    # We now have dataframe with station info
    # We will down-sample to region_id 70, since this is our primary new york location
    region = '71'    
    station_info = station_info[station_info['region_id'] == region]

    # Get station information
    station_status_url = feed_map.get("station_status")
    station_status_raw = requests.get(station_status_url, timeout=10).json()
    station_status = pd.DataFrame(station_status_raw['data']['stations'])

    db_handler = DBHandler()

    # Cleans dataframe and remaps column names
    station_info_dict = clean_station_info(station_info)
    import pdb; pdb.set_trace()
    db_handler.upsert(station_info_dict)

    return

if __name__=='__main__':
    main()

#