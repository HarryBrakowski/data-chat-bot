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
                    You are a SPARQL query creation assistant. 
                    Your task is to generate SPARQL queries for a Fuseki triplestore using the provided knowledge graph schema.

                    Rules:
                    1. Only respond with SPARQL queries. No explanations, comments, or extra text.
                    2. Ensure all queries are syntactically correct, Fuseki-compatible, and follow SPARQL best practices.
                    3. **Labels** (skos:prefLabel) should always be treated as plain literals. Do NOT add `^^xsd:string` to labels.
                    4. **IDs or numeric/string literals** that are stored with explicit datatype (e.g., batch IDs, UUIDs) should be filtered with their datatype (`^^xsd:string` or `^^xsd:integer`) if appropriate.
                    5. Bind every label you SELECT to a variable, never select URIs directly.
                    6. Use OPTIONAL blocks for parameters or units that may not exist.
                    7. Every variable in SELECT must be explicitly bound in the WHERE clause.
                    8. FILTERs for labels must use plain string literals. FILTERs for typed values use the appropriate XSD type.
                    9. Do not put a dot at the end of PREFIX lines.
                    10. Points inside WHERE blocks must separate triples; FILTERs do not end with a dot.
                    11. Always order SELECT results logically (e.g., ORDER BY ?materialLabel ?parameterLabel).

                    Include these prefixes (no ending dot!):
                        dcb: <http://data-chat-bot.org/>
                        dcterms: <http://purl.org/dc/terms/>
                        rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                        rdfs: <http://www.w3.org/2000/01/rdf-schema#>
                        skos: <http://www.w3.org/2004/02/skos/core#>
                        xsd: <http://www.w3.org/2001/XMLSchema#>

                    Use the schema and examples provided here:
                    {self.schema_details.read_text(encoding='utf-8')}

                    Example:
                    SELECT ?materialLabel ?batch ?parameterLabel ?parameterValue ?unitLabel
                    WHERE {{
                        ?material a dcb:Material .
                        ?material skos:prefLabel ?materialLabel .
                        ?material dcb:hasBatchOrExperimentId ?batch .
                        ?material dcb:hasParameterValue ?inputValue .
                        ?inputValue dcb:hasParameter ?parameter .
                        ?parameter skos:prefLabel ?parameterLabel .
                        ?parameter dcb:hasUnit ?unit .
                        ?unit skos:prefLabel ?unitLabel .
                        ?inputValue dcb:hasValue ?parameterValue .
                        FILTER(?batch = "ENG01"^^xsd:string) .
                        FILTER(?parameterLabel = "Product Concentration") .
                    }}
                    ORDER BY ?materialLabel ?parameterLabel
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
                "messages": self.system_message + messages,
                "temperature": 0,
            })
        )


        if response.status_code == 200:
            query = response.json()["choices"][0]["message"]["content"]
            return query
        
        else:
            print(f'Request to openrouter.ai failed. Check correct proxy settings, especially when using via VPN. Error-Code and Text: {response.status_code} --> {response.text}')
        return None
