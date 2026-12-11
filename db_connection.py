import os
from getpass import getpass
from sqlalchemy import create_engine, URL


def get_engine():

    password = os.environ.get("BI_DB_PASSWORD")

    if password is None:
        password = getpass("Enter MySQL password: ")

    return create_engine(URL.create(
        "mysql+pymysql",
        username="root",
        password=password,
        host="localhost",
        port=3306,
        database="business_intelligence"
    ))