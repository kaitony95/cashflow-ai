import os
import getpass

import psycopg

db_user = os.getenv("POSTGRES_USER", "cashflow")
db_name = os.getenv("POSTGRES_DB", "cashflow_db")
db_port = int(os.getenv("POSTGRES_PORT", "5432"))

password = getpass.getpass("PostgreSQL password: ")

with psycopg.connect(
    host="127.0.0.1",
    port=db_port,
    dbname=db_name,
    user=db_user,
    password=password,
) as connection:
    with connection.cursor() as cursor:
        cursor.execute("SELECT current_database()")
        print("Connected database:", cursor.fetchone()[0])
