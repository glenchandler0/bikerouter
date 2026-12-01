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
from sqlalchemy.dialects.postgresql import JSONB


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