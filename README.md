# 🕸️ GraphScout: Hybrid GraphRAG Agent

GraphScout is a production-ready MVP for a **Hybrid Retrieval-Augmented Generation (RAG)** system. It seamlessly combines **Vector Search** (unstructured data) with a **Knowledge Graph** (structured relationships) to answer complex queries with high accuracy and context.

![GraphScout UI](https://img.shields.io/badge/Status-MVP-success) ![License](https://img.shields.io/badge/License-MIT-blue)

## 🚀 Key Features

- **Hybrid Retrieval "Brain"**:
  - **Vector Search**: Uses **ChromaDB** with OpenAI Embeddings to find relevant text chunks.
  - **Knowledge Graph**: Uses **Neo4j** to traverse entity relationships (e.g., *Sam Altman -> CEO -> OpenAI*) for deep context.
  - **Synthesis**: Combines both contexts to generate precise answers using **GPT-4o-mini**.
  
- **Automated Knowledge Extraction**:
  - Uses an LLM agent to extract "Subject -> Predicate -> Object" relationships from raw text during ingestion.
  - Automatically merges new nodes and edges into the graph (idempotent operations).

- **Modern Chat Interface**:
  - Streamlit-based dashboard with a cyberpunk/dark mode aesthetic.
  - Interactive **Graph Visualization** to see the exact subgraph used for answering.
  - Tabbed view for source documents and graph data.

- **Modular Architecture**:
  - **FastAPI** backend for decoupled logic.
  - **Dockerized** Neo4j database.
  - Clean service layer for easy extension.

## 🛠️ Tech Stack

- **Language**: Python 3.11+
- **LLM**: OpenAI (GPT-4o-mini)
- **Orchestration**: LangChain
- **Graph Database**: Neo4j (Docker)
- **Vector Database**: ChromaDB (Local Persistent)
- **Backend**: FastAPI
- **Frontend**: Streamlit + Streamlit Agraph

## 📦 Installation & Setup

### 1. Prerequisites
- **Docker Desktop** (for Neo4j)
- **Python 3.11+**
- **OpenAI API Key**

### 2. Clone the Repository
```bash
git clone https://github.com/Tejasv-Singh/GraphScout.git
cd GraphScout
```

### 3. Environment Setup
Create a `.env` file in the root directory:
```bash
OPENAI_API_KEY=sk-your-openai-api-key-here
NEO4J_URI=bolt://localhost:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=password
```

### 4. Start Infrastructure
Start the Neo4j database container:
```bash
docker-compose up -d
```

### 5. Install Dependencies
Set up a virtual environment and install requirements:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## 🏃‍♂️ Usage

### Start the Backend API
```bash
uvicorn main:app --reload
# API running at http://localhost:8000
```

### Start the Frontend Dashboard
```bash
streamlit run ui/dashboard.py
# UI running at http://localhost:8501
```

### How to Use
1. **Ingest**: Go to the sidebar, paste a text (e.g., a news article), and click "Ingest".
   - *Logic*: The system extracts entities and updates the Neo4j graph + ChromaDB vector store.
2. **Query**: Type a question in the chat bar.
   - *Logic*: The system retrieves vector chunks AND traverses the graph neighbors of key entities in your query.
3. **Explore**:
   - View the formatted **Answer**.
   - Click the **Knowledge Graph** tab to visualize the connected nodes.
   - Click the **Source Context** tab to see the raw text chunks.

## 📂 Project Structure

```
/graph_scout
  ├── app/
  │   ├── api/          # FastAPI Routes (in main.py for MVP)
  │   ├── core/         # Config and QueryEngine Logic
  │   ├── services/     # GraphService and VectorService
  ├── docker/           # Docker resources
  ├── ui/               # Streamlit Dashboard code
  ├── .env              # Environment Variables
  ├── docker-compose.yml# Neo4j Service Definition
  ├── main.py           # Backend Entry Point
  ├── requirements.txt  # Python Dependencies
  └── README.md         # Documentation
```

## 贡献 Contribution
Pull requests are welcome. For major changes, please open an issue first to discuss what you would like to change.

## 📄 License
[MIT](https://choosealicense.com/licenses/mit/)
