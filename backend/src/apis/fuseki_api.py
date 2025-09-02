import os
from pathlib import Path
from dotenv import load_dotenv
import requests
from src.apis.base_api import API

class FusekiApi(API):
    '''
    Fuseki API

        Ensure to have set following environment variables:
            - FUSEKI_BASE_URL (example: http://localhost:3030/)
            - FUSEKI_USER (example: admin)
            - FUSEKI_PW (example: pw)
            - FUSEKI_DATASET (example: triple_store)
    '''
    def __init__(self):
        self.base_url=os.getenv('FUSEKI_BASE_URL', "http://localhost:3030/").rstrip("/")
        self.dataset_name=os.getenv('FUSEKI_DATASET', "triple_store")
        super().__init__()

    def _request(self, query:str):
        '''
        simple helper to define the post request
        '''
        # env
        _user=os.getenv('FUSEKI_USER', "admin")
        _pw=os.getenv('FUSEKI_PW', "pw")
        return requests.post(
            url = f"{self.base_url}/{self.dataset_name}/sparql",
            headers = { "Content-Type": "application/x-www-form-urlencoded" }, 
            auth = ( _user, _pw ),
            data = {'query': query},
            proxies = {'http': None, 'https': None} # important for local execution
        )

    def _connect(self):
        '''
        no real connection -- but used as connection test
        '''
        # query
        query = """
            SELECT ?subj ?prd ?obj
            WHERE {
                ?subj ?prd ?obj .
            }
            LIMIT 1
        """
        # request
        response = self._request(query)

        if response.status_code == 200:
            print("Connection to Fuseki works!")
        else:
            print("Error during Fuseki Connection Test", response.status_code, response.text)
    

    def _table(self):
        pass

    def close(self):
        print('Closed Fuseki Query Session')

    def get_table(self, query:str):
        '''
        Execute the SPARQL query and return the results as dictionary.
        Example output:
        {
            'columns': ['col1', 'col2', ...],
            'row_data': [
                {'col1':'val', 'col2':'val', ...}, 
                {...}, 
                ...
            ]
        }
        '''
        response:dict = self._request(query).json()

        # get the body and columns
        body:list[dict] = response.get('results', {}).get('bindings', [])
        cols:list = response.get('head', {}).get('vars', [])
        
        # transform to ag grid compatible rowData format
        row_data = [{k:v.get('value') for k,v in row.items()} for row in body]
        return {'columns': cols, 'row_data': row_data}






if __name__ == "__main__":
    # for testing purposes
    load_dotenv(Path(__file__).parent.parent.parent / '.env')
    with FusekiApi() as api:
        q ="""
            SELECT ?subj ?prd ?obj
            WHERE {
                ?subj ?prd ?obj .
            }
            LIMIT 1
        """
        response = api.get_table(q)
        pass
