import pandas as pd

from db.postgresql import DBHandler
from endpoint.gbfs import GBFSHandler

# 
from sqlalchemy import (
    MetaData,
    Table,
    Column,
    String,
    Float,
    Integer,
    Boolean,
    DateTime,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB, insert
class StationStatus:
    metadata = MetaData()

    stations = Table(
        "station_status", # TODO: Validate name
        metadata,
        # TODO: Fill in
    )

def insert_station_info(records, db_handler):
    # TODO: STUB
    # - Will use StationStatus class here in order
    #   to build insert command based on specifics of station_status
    return

# Format batch of dicts into a pandas df to be handled
def clean_station_status(batch):

    import pdb; pdb.set_trace()
    # Has nested structure, but seems to work pretty well off the bat
    #   - However, we'll probabyl still want to restructure it
    df = pd.DataFrame(batch)

    # Current format
    # Pretty likely to change by station_status info
    # Can check by trying to read in entire batch
    # Also probably won't really work with pd with these sublists and stuff
    # {
    #     'station_id': '66dc292c-0aca-11e7-82f6-3863bb44ef7c',
    #     'num_bikes_available': 0,
    #     'num_bikes_disabled': 0,
    #     'num_docks_available': 0,
    #     'num_docks_disabled': 0,
    #     'is_installed': 0,
    #     'is_renting': 0,
    #     'is_returning': 0,
    #     'last_reported': 86400,
    #     'vehicle_types_available': [
    #         {'vehicle_type_id': '1', 'count': 0},
    #         {'vehicle_type_id': '2', 'count': 0}
    #     ],
    #     'num_ebikes_available': 0
    # }
    # For now, we primarily need:
    # - station_id
    # - num_bikes_available
    # - num_docks_avilable
    # - Last reported? What is this a timestamp?
    #   - Does this tell us how accurate that current info is?
    # TODO: Research
    # - Do any of the other fields influence whether 
    #   those many bikes or docks are available?
    # - is_renting, is_returning
    # - Are vehicle types just subsets of the bikes / docks avilable?
    #   - This this just for extra info?

    # How API names it vs how it is in DB
    column_mappings = {
        "":"" # TODO: STUB
    }

    df = df.rename(columns=column_mappings)
    df = df.astype(object).where(pd.notnull(df), None)

    # Don't need to drop duplicates, since they're status polls
    # df = df.drop_duplicates(subset=["station_id"], keep="last")
    
    records = df.to_dict(orient="records")

    return records

def ingestion(data_stream, db_handler, batch_size=50):
    
    batch = []

    # TODO: For now we're literally looping through a list, but later
    # it might be a real producer
    for raw_entry in data_stream:

        batch.append(raw_entry)

        if(len(batch) >= batch_size):
            clean_batch = clean_station_status(batch)
            status = insert_station_info(clean_batch, db_handler)
            print("Batch inserted!")

            batch = []

    # Remaining batch
    clean_batch = clean_station_status(batch)
    status = insert_station_info(clean_batch, db_handler)

    return

def main():
    # Handler functions needed
    db_handler = DBHandler()
    data_src = GBFSHandler()

    # TODO: Loop would go here
    data_stream = data_src.get_station_status()

    ingestion(data_stream, db_handler)

if __name__ == '__main__':
    main()