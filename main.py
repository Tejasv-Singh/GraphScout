from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List
import uvicorn
from contextlib import asynccontextmanager

from app.services.graph_service import GraphService
from app.services.vector_service import VectorService
from app.core.query_engine import QueryEngine

# Global instances
graph_service = None
vector_service = None
query_engine = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global graph_service, vector_service, query_engine
    graph_service = GraphService()
    vector_service = VectorService()
    query_engine = QueryEngine()
    yield
    if graph_service:
        graph_service.close()

app = FastAPI(title="GraphScout", lifespan=lifespan)

class IngestRequest(BaseModel):
    text: str

class QueryRequest(BaseModel):
    query: str

class QueryResponse(BaseModel):
    answer: str
    context: Dict[str, Any]

@app.post("/ingest")
async def ingest_text(request: IngestRequest):
    try:
        # 1. Graph Extraction
        relationships = graph_service.extract_and_store(request.text)
        
        # 2. Vector Embedding
        chunks_count = vector_service.ingest_document(request.text)
        
        return {
            "status": "success",
            "message": "Ingestion complete",
            "details": {
                "relationships_extracted": len(relationships),
                "chunks_embedded": chunks_count
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/query", response_model=QueryResponse)
async def query_knowledge(request: QueryRequest):
    try:
        result = query_engine.answer_question(request.query)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
