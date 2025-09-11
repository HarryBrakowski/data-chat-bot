from pathlib import Path
from rdflib import Graph, Namespace, URIRef, Literal, RDF, RDFS, XSD, DCTERMS, SKOS
import requests
import pandas as pd

class TripleParser:
    '''
    A class to parse database rows into RDF triples using rdflib.
    Specifically designed to handle the data model defined in project 'Industry Data Navigator'.
    '''
    def __init__(self):
        self.g = Graph()
        self.dcb = Namespace("http://data-chat-bot.org/")
        self._namespace_bindings()
        self._add_classes()
        self._add_property_definitions()
        self._initialize_parameter_type_instances()
        
    def _namespace_bindings(self):
        self.g.bind("dcb", self.dcb)
        self.g.bind("rdf", RDF)              # optional, bound by default -- but creates nice prefix header in serialization
        self.g.bind("rdfs", RDFS)            # optional, bound by default -- but creates nice prefix header in serialization
        self.g.bind("xsd", XSD)              # optional, bound by default -- but creates nice prefix header in serialization
        self.g.bind("dcterms", DCTERMS)      # optional, bound by default -- but creates nice prefix header in serialization
        self.g.bind("skos", SKOS)            # optional, bound by default -- but creates nice prefix header in serialization



    def _add_classes(self):
        class_uris = [
            # core classes coming from the main tables
            self.dcb.Material,
            self.dcb.MaterialSelectOption,
            self.dcb.Parameter,
            self.dcb.ParameterSelectOption,
            self.dcb.InputValue,
            # dynamic classes resulting from 'select type' columns in main tables
            # Material related
            self.dcb.Project,
            self.dcb.Department,
            self.dcb.Procedure,
            self.dcb.UnitProcedure,
            self.dcb.Operation,
            # Parameter related
            self.dcb.ParameterType,
            self.dcb.ParameterGroup,
            self.dcb.Unit,
        ]
        for uri in class_uris:
            self.g.add((uri, RDF.type, RDFS.Class))



    def _add_property_definitions(self):
        # define all "object-properties" based on the postgres schema / data model
        # "datatype-properties" must come from standard vocabularies like XSD, FOAF, DC, etc.
        # see https://www.w3.org/TR/owl2-primer/#Object_and_Datatype_Properties
        property_uris = [
            # Material related
            {'property': self.dcb.hasProject, 'domain': self.dcb.Material, 'range': self.dcb.MaterialSelectOption},
            {'property': self.dcb.hasDepartment, 'domain': self.dcb.Material, 'range': self.dcb.MaterialSelectOption},
            {'property': self.dcb.hasProcedure, 'domain': self.dcb.Material, 'range': self.dcb.MaterialSelectOption},
            {'property': self.dcb.hasBatchOrExperimentId, 'domain': self.dcb.Material, 'range': XSD.string}, # no select type -- can point directly to its literal
            {'property': self.dcb.hasUnitProcedure, 'domain': self.dcb.Material, 'range': self.dcb.MaterialSelectOption},
            {'property': self.dcb.hasOperation, 'domain': self.dcb.Material, 'range': self.dcb.MaterialSelectOption},
            # Parameter related
            {'property': self.dcb.hasParameterType, 'domain': self.dcb.Parameter, 'range': self.dcb.ParameterType},
            {'property': self.dcb.hasParameterGroup, 'domain': self.dcb.Parameter, 'range': self.dcb.ParameterSelectOption},
            {'property': self.dcb.hasUnit, 'domain': self.dcb.Parameter, 'range': self.dcb.ParameterSelectOption},
            # InputValue related
            {'property': self.dcb.hasParameter, 'domain': self.dcb.InputValue, 'range': self.dcb.Parameter},
            {'property': self.dcb.hasParameterValue, 'domain': self.dcb.Material, 'range': self.dcb.InputValue},
            {'property': self.dcb.hasValue, 'domain': self.dcb.InputValue, 'range': XSD.string},
        ]
        for node in property_uris:
            self.g.add((node['property'], RDF.type, RDF.Property))
            self.g.add((node['property'], RDFS.domain, node['domain']))
            self.g.add((node['property'], RDFS.range, node['range']))



    def _initialize_parameter_type_instances(self):
        # define specific instances of ParameterType
        parameter_types = [
            {'uri': self.dcb['parameter_type/select'], 'label': 'Select'},
            {'uri': self.dcb['parameter_type/number'], 'label': 'Number'},
            {'uri': self.dcb['parameter_type/text'], 'label': 'Text'},
            {'uri': self.dcb['parameter_type/largeText'], 'label': 'Large Text'},
            {'uri': self.dcb['parameter_type/date'], 'label': 'Date'},
        ]
        for pt in parameter_types:
            self.g.add((pt['uri'], RDF.type, self.dcb.ParameterType))
            self.g.add((pt['uri'], SKOS.prefLabel, Literal(pt['label'])))



    @property
    def COLUMN_TO_CLASS(self):
        '''
        essential mapping from 'materials_column_name' and 'parameters_column_name' in select option tables
        '''
        return {
            "project": self.dcb.Project,
            "department": self.dcb.Department,
            "procedure": self.dcb.Procedure,
            "unit_procedure": self.dcb.UnitProcedure,
            "operation": self.dcb.Operation,

            "group": self.dcb.ParameterGroup,
            "unit": self.dcb.Unit,
        }



    # define parsing functions for each table
    def parse_material_select_option(self, row:dict|pd.Series):
        ''' Parser specific for table "materials_select_options" '''
        instance = self.dcb[f"material_select_option/{row['id']}"]
        self.g.add((instance, RDF.type, self.dcb.MaterialSelectOption))
        self.g.add((instance, DCTERMS.created, Literal(row['timestamp'], datatype=XSD.dateTime)))
        self.g.add((instance, RDF.type, self.COLUMN_TO_CLASS[row['materials_column_name']])) # important dynamic bridge to classes above (e.g. Project, Department, Procedure, UnitProcedure, Operation)
        self.g.add((instance, SKOS.prefLabel, Literal(row['label'])))


    def parse_material(self, row:dict|pd.Series):
        ''' Parser specific for table "materials" '''
        instance = self.dcb[f"material/{row['id']}"]
        self.g.add((instance, RDF.type, self.dcb.Material))
        self.g.add((instance, self.dcb.uuid, Literal(row['uuid'], datatype=XSD.string)))
        self.g.add((instance, DCTERMS.created, Literal(row['timestamp'], datatype=XSD.dateTime)))

        self.g.add((instance, self.dcb.hasProject, self.dcb[f"material_select_option/{row['project']}"])) # bridge to material_select_option
        self.g.add((instance, self.dcb.hasDepartment, self.dcb[f"material_select_option/{row['department']}"]))
        self.g.add((instance, self.dcb.hasProcedure, self.dcb[f"material_select_option/{row['procedure']}"]))
        self.g.add((instance, self.dcb.hasBatchOrExperimentId, Literal(row['batch_id'], datatype=XSD.string))) # important -- point to literal
        self.g.add((instance, self.dcb.hasUnitProcedure, self.dcb[f"material_select_option/{row['unit_procedure']}"]))
        self.g.add((instance, self.dcb.hasOperation, self.dcb[f"material_select_option/{row['operation']}"]))

        self.g.add((instance, SKOS.prefLabel, Literal(row['material_name'])))
        self.g.add((instance, DCTERMS.description, Literal(row['description'])))


    def parse_parameter_select_option(self, row:dict|pd.Series):
        ''' Parser specific for table "parameters_select_options" '''
        instance = self.dcb[f"parameter_select_option/{row['id']}"]
        self.g.add((instance, RDF.type, self.dcb.ParameterSelectOption))
        self.g.add((instance, DCTERMS.created, Literal(row['timestamp'], datatype=XSD.dateTime)))
        self.g.add((instance, RDF.type, self.COLUMN_TO_CLASS[row['parameters_column_name']])) # important dynamic bridge to classes above (e.g. ParameterGroup, Unit)
        self.g.add((instance, SKOS.prefLabel, Literal(row['label'])))


    def parse_parameter(self, row:dict|pd.Series):
        ''' Parser specific for table "parameters" '''
        instance = self.dcb[f"parameter/{row['id']}"]
        self.g.add((instance, RDF.type, self.dcb.Parameter))
        self.g.add((instance, self.dcb.uuid, Literal(row['uuid'], datatype=XSD.string)))
        self.g.add((instance, DCTERMS.created, Literal(row['timestamp'], datatype=XSD.dateTime)))

        self.g.add((instance, self.dcb.hasParameterType,  self.dcb[f"parameter_type/{row['type']}"])) # bridge to dcb.ParameterType instances
        self.g.add((instance, self.dcb.hasParameterGroup, self.dcb[f"parameter_select_option/{row['group_id']}"])) # bridge to parameter_select_option
        self.g.add((instance, self.dcb.hasUnit, self.dcb[f"parameter_select_option/{row['unit_id']}"]))

        self.g.add((instance, SKOS.prefLabel, Literal(row['name'])))


    def parse_input_value(self, row:dict|pd.Series):
        ''' Parser specific for table "input_values" '''
        value_instance = self.dcb[f"input_value/{row['id']}"]
        material_instance = self.dcb[f"material/{row['material_id']}"]
        parameter_instance = self.dcb[f"parameter/{row['parameter_id']}"]

        # link input value to material
        self.g.add((material_instance, self.dcb.hasParameterValue, value_instance))

        # define the input value instance
        self.g.add((value_instance, RDF.type, self.dcb.InputValue)) # important to type the blank node with dcb.InputValue
        self.g.add((value_instance, DCTERMS.created, Literal(row['timestamp'], datatype=XSD.dateTime)))
        self.g.add((value_instance, self.dcb.hasParameter, parameter_instance)) # bridge to parameter
        self.g.add((value_instance, self.dcb.hasValue, Literal(row['value'], datatype=XSD.string))) # using string for simplicity; could be improved by using the parameter type info



    def save_turtle(self, filename:str=Path(__file__).parent/"triples_output.ttl"):
        """ Serialize graph as turtle and save to a file in current folder """
        turtle_data = self.g.serialize(format="turtle")
        path = Path(filename)
        path.write_text(turtle_data, encoding="utf-8")
        print(f"Turtle file written to {path.resolve()}")


    def post_to_store(self, base_url:str="http://localhost:3030/", user:str="admin", pw:str="pw", dataset_name:str="triple_store"):
        '''
        post all triples to a running triplestore (e.g. Apache Jena Fuseki)

        Arguments:
            :base_url: base url of the triplestore, including port, default is "http://localhost:3030/" (for local docker container)
            :user: username for authentication, default is "admin"
            :pw: password for authentication, default is "pw"
            :dataset_name: name of the dataset in the triplestore, default is "triple_store"
        '''
        # serialize the graph to Turtle format
        turtle_data = self.g.serialize(format="turtle")

        # post the Turtle data to the triplestore's data endpoint
        response = requests.post(
            url = f"{base_url.rstrip("/")}/{dataset_name}/data?default", 
            headers = { "Content-Type": "text/turtle" }, 
            auth = ( user, pw ),
            data = turtle_data
        )
        if response.status_code == 200:
            print("data successfully posted to the triplestore.")
        else:
            print("error during post request", response.status_code, response.text)
