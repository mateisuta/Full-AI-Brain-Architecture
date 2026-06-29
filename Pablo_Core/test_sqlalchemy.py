import os
from sqlalchemy import create_engine, MetaData, Table, Column, Integer, String, Float
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.dialects.postgresql import insert as pg_insert

metadata = MetaData()

users_table = Table(
    'users', metadata,
    Column('id', Integer, primary_key=True),
    Column('email', String(255), unique=True, nullable=False),
    Column('password_hash', String(255), nullable=False),
    Column('balance', Float, default=1.0),
    Column('name', String(255))
)

ip_tracking_table = Table(
    'ip_tracking', metadata,
    Column('ip_address', String(255), primary_key=True),
    Column('spent', Float, default=0.0)
)
