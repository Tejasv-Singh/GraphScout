from typing import List
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from app.core.config import settings
import chromadb

class VectorService:
    def __init__(self):
        self.embeddings = OpenAIEmbeddings(api_key=settings.OPENAI_API_KEY)
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        # Persistent ChromaDB
        self.vector_store = Chroma(
            collection_name="graph_scout",
            embedding_function=self.embeddings,
            persist_directory="./chroma_db"
        )

    def ingest_document(self, text: str):
        docs = [Document(page_content=text)]
        splits = self.text_splitter.split_documents(docs)
        self.vector_store.add_documents(documents=splits)
        return len(splits)

    def similarity_search(self, query: str, k: int = 3) -> List[str]:
        results = self.vector_store.similarity_search(query, k=k)
        return [doc.page_content for doc in results]
