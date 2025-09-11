- Query Creation via LLM
    - create json structure: {"message": "", "query": ""}
    - add query validation logic
        - query creation loop until all errors are resolved
        - errors:
            all "values" of a specific column are missing
            rdf classes are queried (search for http tags)
