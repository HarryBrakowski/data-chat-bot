# Data Chat Bot

💬 **Data Chat Bot** – Query your relational data as a Knowledge Graph using RDF, SPARQL, and LLMs.

This project extracts data from a **PostgreSQL database** into an **RDF triple store (Fuseki)** and enables querying via a **natural language interface** powered by LLMs.
It is intended as a prototype for knowledge graph exploration, semantic data access, and demonstration purposes.

---

## 🚀 Features
🚀 Features
🔄 ETL Pipeline: PostgreSQL → RDF Triples → Fuseki
📦 Triple Store: Data persisted in Apache Jena Fuseki
🤖 LLM Layer: Natural language → SPARQL query → Answer
🌐 API Layer: Flask endpoint for queries and responses

---

## 🏗 Architecture
```text
PostgreSQL → ETL (Python/rdflib) → Fuseki (Triple Store) → LLM → Natural Language Answer
```


🐳 Local Environment with Docker

To run everything locally, both PostgreSQL and Fuseki should run as Docker containers.
The PostgreSQL database should be initialized with the schema + template data from [Industry Data Navigator](https://github.com/HarryBrakowski/idn).
To create the default dataset within fuseki just run the etl pipeline manually
```cmd
# run etl pipeline
cd backend
python -m src.etl.etl

PostgreSQL
```cmd
# Start a Docker container
docker run --name mypg -e POSTGRES_PASSWORD=pw -p 5432:5432 -d postgres:16

# Optional: stop / start container
docker stop mypg
docker start mypg
```

Fuseki
```cmd
# Create a named volume for persistent data
docker volume create fuseki-data

# Start the Fuseki container
docker run -d --name fuseki \
  -p 3030:3030 \
  -v fuseki-data:/fuseki \
  -e FUSEKI_DATASET_1=triple_store \
  -e ADMIN_PASSWORD=pw \
  stain/jena-fuseki
```

⚡ Quickstart ETL
```cmd
# Activate virtual environment
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
.venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt

# Run the ETL script
python -m src.etl.etl
```

🔑 OpenRouter API
Create an account at [OpenRouter](https://openrouter.ai).
Generate an API token.
Add it to your environment variables:


## 💻 Installation and Setup
### 1. Backend Setup
```bash
cd backend

# Create and activate venv
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/macOS
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# (Optional) initialize with test data
setx INITIALIZE_DATA 1  # Windows
export INITIALIZE_DATA=1 # Linux/macOS

# Start the Flask server
python app.py
```
The Flask server will start and listen on http://127.0.0.1:5000 by default.  
If using another port adapt 'backendUrl' in frontend/src/api-calls/api-calls.js.

### 2. Frotend Setup
```bash
# Navigate to the frontend folder
cd frontend

# Install Node dependencies
npm install

# Start the frontend development server
npm run dev
```


💡 Notes
LLM API and Fuseki run locally on ports 8000 and 3030, respectively.
Secrets should be stored in .env files or Docker environment variables.
Deployment (e.g. Railway, Fly.io) requires updating environment configs and URLs.

📚 GitHub Topics
rdf · knowledge-graph · sparql · llm · chatbot · semantic-web · postgres · etl

⚠️ Prototype Status
This is an early-stage prototype showcasing how LLMs can translate natural language into queries and automate data extraction and visualization.
The implementation is not production-ready. Some features are simplified or incomplete, and further development is encouraged.