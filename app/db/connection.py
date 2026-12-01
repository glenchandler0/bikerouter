import os
from sqlalchemy import create_engine, text, func
from sqlalchemy.engine import URL
from sqlalchemy.dialects.postgresql import insert

from db.tables import stations

PASSWORD = os.environ["POSTGRES_PASSWORD"]

# TODO: How do we handle inserts for any type of entry / table?
# - What's the best way to do this intermediate management stuff in python?
class DBHandler():
    def __init__(self):
        # TODO: Should this be read from the compose.yaml file?
        url_object = URL.create(
            drivername="postgresql+psycopg",
            username="bikerouter",
            password=PASSWORD,
            host="localhost",
            port=5432,
            database="bikerouter",
        )

        self.engine = create_engine(url_object, pool_pre_ping=True)

        try:
            with self.engine.connect() as conn:
                result = conn.execute(text("SELECT 1"))
                print("Connection successful! Result:", result.scalar())
        except Exception as e:
            print("Connection failed:", e)

    # TODO: Types
    def upsert(self, records):
        if not records:
            return

        stmt = insert(stations).values(records)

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

        with self.engine.begin() as connection:
            connection.execute(stmt)
    
    def close(self):
        self.engine.dispose()