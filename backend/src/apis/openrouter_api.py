import os
import requests
import json
from dotenv import load_dotenv
from pathlib import Path

# best free models 
# see total list at https://openrouter.ai/models?q=free
#       Meta: Llama 4 Scout (17B, 16E)        --> meta-llama/llama-4-scout:free
#       Meta: Llama 3.2 3B Instruct           --> meta-llama/llama-3.2-3b-instruct:free
#       Google: Gemma 2 9B (free)             --> google/gemma-2-9b-it:free
#       Dolphin 3.0 R1 Mistral 24B            --> cognitivecomputations/dolphin3.0-r1-mistral-24b:free

class OpenRouterAPI:
    def __init__(self):
        load_dotenv(Path(__file__).parent.parent.parent / '.env')
        self.API_KEY = os.getenv('OPENROUTER_API_KEY')
        self.schema_details = Path(__file__).parent.parent / 'etl' / 'template.ttl'

    @property
    def system_message(self):
        return [
            {
                "role": "system",
                "content": f"""
                    You are a SPARQL query creation assistant. Upon receiving a request,
                    you will create a SPARQL query to retrieve the requested information
                    from a knowledge graph. You will only respond with the SPARQL query
                    and nothing else. DO NOT include any explanations or additional text (like ending with <|python_end|>).
                    Ensure that the SPARQL query is syntactically correct, Fuseki-compatible,
                    and follows SPARQL best practices.

                    Rules:
                        - Whenever a resource has a URI, always bind its human-readable label to a separate variable and use that in SELECT. Never put the URI directly in SELECT
                        - Use skos:prefLabel or literals for all entities, parameters, departments, groups, and materials.
                        - Include unit prefLabels for all parameters where available.
                        - Every variable that is included in the SELECT statement **must have a corresponding triple binding in the WHERE clause**.
                        - Always bind the label you filter on in the WHERE clause (e.g., ?department skos:prefLabel "Department A") even if it is already used for filtering.
                        - Use OPTIONAL blocks for parameters that may not exist, and filter inside the block by label.
                        - Do not put a dot at the end of PREFIX lines.
                        - Points inside WHERE blocks must separate triples; FILTERs do not end with a dot.
                        - Never skip binding any label variable, even if it seems redundant; all SELECT variables must be bound explicitly.
                        - When filtering by literal values, still bind a variable for the label you want to select.


                    Example of a correct SPARQL query (labels only, optional values, units included):

                    SELECT ?departmentLabel ?materialLabel ?parameterLabel ?parameterValue ?unit
                    WHERE {{
                        ?material a dcb:Material .
                        ?material dcb:hasDepartment ?department .
                        ?material skos:prefLabel ?materialLabel .
                        ?department skos:prefLabel "Department A" .
                        ?department skos:prefLabel ?departmentLabel .
                        ?material dcb:hasParameterValue ?inputValue .
                        ?inputValue dcb:hasParameter ?parameter .
                        ?parameter skos:prefLabel ?parameterLabel .
                        ?parameter dcb:hasUnit ?unit .
                        ?parameter dcb:hasParameterGroup ?group .
                        ?group skos:prefLabel "Mass Balance" .
                        ?inputValue dcb:hasValue ?parameterValue .
                    }}
                    ORDER BY ?materialLabel ?parameterLabel

                    For query creation, use the following schema details and examples:
                    {self.schema_details.read_text(encoding='utf-8')}

                    Include these prefixes (no ending dot!):
                        dcb: <http://data-chat-bot.org/>
                        @prefix dcterms: <http://purl.org/dc/terms/>
                        @prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                        @prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#>
                        @prefix skos: <http://www.w3.org/2004/02/skos/core#>
                        @prefix xsd: <http://www.w3.org/2001/XMLSchema#>
                """
            },
        ]
    


    def create_sparql_query(self, messages:list[dict]) -> str | None:
        '''
        messages example:
        messages = [
            {
                "role": "user", 
                "content": "Kannst du mir eine Liste der verfügbaren Parameter für Abteilung A ausgeben? Bitte ohne Egebnisese oder so. nur Die parameter."
            },
        ]
        '''
        response = requests.post(
            url="https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {self.API_KEY}",
                "HTTP-Referer": "<YOUR_SITE_URL>", # Optional. Site URL for rankings on openrouter.ai.
                "X-Title": "<YOUR_SITE_NAME>", # Optional. Site title for rankings on openrouter.ai.
            },
            data=json.dumps({
                "model": "meta-llama/llama-4-scout:free",
                "messages": self.system_message + messages
            })
        )


        if response.status_code == 200:
            query = response.json()["choices"][0]["message"]["content"]
            return query
        
        else:
            print(f'Request to openrouter.ai failed. Check correct proxy settings, especially when using via VPN. Error-Code and Text: {response.status_code} --> {response.text}')
        return None
