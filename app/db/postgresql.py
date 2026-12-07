import os
from sqlalchemy import create_engine, text, func
from sqlalchemy.engine import URL
from sqlalchemy.dialects.postgresql import insert

PASSWORD = os.environ["POSTGRES_PASSWORD"]

# TODO: How do we handle inserts for any type of entry / table?
# - What's the best way to do this intermediate management stuff in python?
# - This will get sub-classed per table 
class DBHandler():
    def __init__(self):
        # TODO: Should this be read from the compose.yaml file?
        # TODO: Does this handle different tables?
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
    
    def upsert(self, stmt):
        with self.engine.begin() as connection:
            connection.execute(stmt)

    def close(self):
        self.engine.dispose()