from flask import request, jsonify
from src.apis.openrouter_api import OpenRouterAPI
from src.apis.fuseki_api import FusekiApi



def register_routes(app):

    @app.route("/api/v1/llm/get-data", methods=["POST"])
    def request_data_via_llm_query():
        data:dict = request.json
        print("Received frontend data for api-call '/api/v1/llm/get-data'")

        # data example: {'messages': [{'message': '', 'sender': '', 'direction': ''}, {...}, ...]}
        chat_messages = data.get("messages", {})
        if not chat_messages:
            return jsonify('Error during api-call "/api/v1/llm/get-data". Invalid Chat Messages')
        
        # convert chat_messages to openrouter-compatible structure
        api_messages = [ {'role': m.get('sender'), 'content': m.get('message')} for m in chat_messages ]

        # create the query
        query = OpenRouterAPI().create_sparql_query(api_messages)


        # logging
        print("____CHAT MESSAGES____")
        for message in chat_messages[1:]:
            m = message.get('message')
            print(m)
        print("____QUERY____")
        print(query)

        if query:
            # query cleaning
            query = (query
                .replace("<|python_end|>", "")
            )

            # execute the query to get the data from fuseki
            with FusekiApi() as api:
                data = api.get_table(query)

            # return in ag-grid / chat compatible form
            return jsonify({
                    "sender": "assistant", 
                    "message": "", 
                    'columnDefs': [{'field':col, 'headerName':col} for col in data.get('columns')], 
                    'rowData':data.get('row_data')
                })
        
        return jsonify(None)
