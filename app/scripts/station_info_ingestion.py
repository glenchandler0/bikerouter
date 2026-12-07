

# Class to go through full pipeline of fetching transforming and uploading station info

# Done so in separateable functions that can be picked up and moved later
# Follows the general structure that will eventually be abstracted into an ingestion worker

import requests
import pandas as pd

# TODO: 
# - Change to have one handler per input endpoint type (e.g. gbfs)
# - DBHandler should be per table, and assumes schema is already met
# - This file itself will be broken out into a data formatter type to ensure
#   an internal representation
from db.postgresql import DBHandler
from endpoint.gbfs import GBFSHandler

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

# TODO:
# - Will be in its own table-specific DB Handler class
class StationInfo:
    metadata = MetaData()

    stations = Table(
        "stations",
        metadata,

        Column("station_id", String, primary_key=True),
        Column("name", String, nullable=False),
        Column("short_name", String),

        Column("longitude", Float, nullable=False),
        Column("latitude", Float, nullable=False),

        Column("region_id", String),
        Column("capacity", Integer),

        Column("rental_uris", JSONB),
        Column("is_charging", Boolean),

        Column("is_active", Boolean, nullable=False, server_default="TRUE"),

        Column("created_at", DateTime(timezone=True),
            nullable=False, server_default=func.now()),

        Column("updated_at", DateTime(timezone=True),
            nullable=False, server_default=func.now()),
    )



# Takes a batch in the correct format and uploads it
# This enforces the schema for entry
# TODO: Would be better to fetch this from the transformation layer
# or even just assume its already in the right format
# - This would be in the data formatting 
# - Builds an upsert statement for DB
# - This will eventually be in the table-specific DB Handler subclass
def upsert_station_info(records, db_handler):
    if not records:
        return

    stmt = insert(StationInfo.stations).values(records)

    stmt = stmt.on_conflict_do_update(
        index_elements=["station_id"],
        set_={
            "name": stmt.excluded.name,
            "short_name": stmt.excluded.short_name,
            "longitude": stmt.excluded.longitude,
            "latitude": stmt.excluded.latitude,
            "region_id": stmt.excluded.region_id,
            "capacity": stmt.excluded.capacity,
            "rental_uris": stmt.excluded.rental_uris,
            "is_charging": stmt.excluded.is_charging,
            "updated_at": func.now(),
        },
    )

    db_handler.upsert(stmt)

# NOTE: This is our intermediate layer internal representation
# - This is what the table-specific DB Handler assumes
# Layer for mapping indices and cleaning data
# Currently done on a big batch via pandas, but can be something else in the future
def clean_station_info(batch):

    df = pd.DataFrame(batch)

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

# Actual driver code
# TODO: This could be done on a timer
def ingestion(data_stream, db_handler, batch_size=50):
    
    batch = []

    # TODO: For now we're literally looping through a list, but later
    # it might be a real producer
    for raw_entry in data_stream:

        batch.append(raw_entry)

        if(len(batch) >= batch_size):
            clean_batch = clean_station_info(batch)
            status = upsert_station_info(clean_batch, db_handler)
            print("Batch inserted!")

            batch = []

    # Remaining batch
    clean_batch = clean_station_info(batch)
    status = upsert_station_info(clean_batch, db_handler)

    return

def main():
    #
    db_handler = DBHandler()
    # For all these cases, we're getting
    # the latest entire data dump
    data_src = GBFSHandler()
    data_stream = data_src.get_station_info()

    ingestion(data_stream, db_handler)

if __name__ == '__main__':
    main()