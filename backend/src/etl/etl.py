import os
from src.etl.parser import TripleParser
from src.apis.sql_api import SQLApi
from dotenv import load_dotenv
from pathlib import Path

# load environment variables from .env file
load_dotenv(Path(__file__).parent.parent.parent / '.env')

# instantiate the parser to connect to the triplestore
parser = TripleParser()


with SQLApi() as api:
    # get 'material_select_option' table
    df = api.get_table(schema="public", table="materials_select_options")
    for index, row in df.iterrows():
        parser.parse_material_select_option(row)

    # get 'materials' table
    df = api.get_table(schema="public", table="materials")
    for index, row in df.iterrows():
        parser.parse_material(row)

    # get 'parameter_select_option' table
    df = api.get_table(schema="public", table="parameters_select_options")
    for index, row in df.iterrows():
        parser.parse_parameter_select_option(row)

    # get 'parameters' table
    df = api.get_table(schema="public", table="parameters")
    for index, row in df.iterrows():
        parser.parse_parameter(row)

    # get 'input_data' table
    df = api.get_table(schema="public", table="input_data")
    for index, row in df.iterrows():
        parser.parse_input_value(row)    

# save the triples to a turtle file and post to the triplestore
parser.save_turtle()
parser.post_to_store(
    base_url=os.getenv('FUSEKI_BASE_URL', "http://localhost:3030/"), 
    user=os.getenv('FUSEKI_USER', "admin"), 
    pw=os.getenv('FUSEKI_PW', "pw"),
    dataset_name=os.getenv('FUSEKI_DATASET', "triple_store")
)
