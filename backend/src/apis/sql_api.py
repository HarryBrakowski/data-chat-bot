import os
from pathlib import Path
from urllib.parse import quote
from dotenv import load_dotenv
from src.apis.base_api import API
import psycopg2

class SQLApi(API):
    '''
    API Subclass to handle API logic for SQL Databases (primarily Postgres)
    '''

    def _connect(self):
        try:            
            # creds and conn-string -- conn-string-schema: "jdbc:postgresql://host:port/database_name"
            DATABASE_URL = os.getenv("DATABASE_URL")
            if DATABASE_URL is None:
                raise ValueError("DATABASE_URL environment variable not set")

            conn = psycopg2.connect(DATABASE_URL, sslmode='disable')
            print("successfully connected to the sql database")
            return conn
        
        except Exception as e:
            print("could not connect to the sql database. following error occured:", e)
            raise ConnectionError from e

    def _table(self, schema, table):
        '''
        Create a clean string encoding the path to the table
        '''
        return f"{schema}.{table}"

    def close(self):
        super().close()


if __name__ == "__main__":
    # for testing purposes
    load_dotenv(Path(__file__).parent.parent.parent / '.env')
    with SQLApi() as api:
        df = api.get_table(schema="public", table="materials", limit=5)
        print(df)
