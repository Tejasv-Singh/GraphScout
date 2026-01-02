from typing import List, Dict, Any
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field
from app.services.graph_service import GraphService
from app.services.vector_service import VectorService
from app.core.config import settings

class QueryEngine:
    def __init__(self):
        self.graph_service = GraphService()
        self.vector_service = VectorService()
        self.llm = ChatOpenAI(model="gpt-4o-mini", api_key=settings.OPENAI_API_KEY)

    def answer_question(self, query: str) -> Dict[str, Any]:
        # 1. Vector Retrieval
        vector_context = self.vector_service.similarity_search(query, k=3)
        
        # 2. Graph Retrieval
        graph_context = []
        entities = self._extract_entities(query)
        for entity in entities:
            neighborhood = self.graph_service.get_neighborhood(entity)
            graph_context.extend(neighborhood)
        
        # 3. Synthesis
        final_answer = self._synthesize_answer(query, vector_context, graph_context)
        
        return {
            "answer": final_answer,
            "context": {
                "vector": vector_context,
                "graph": graph_context,
                "entities": entities
            }
        }

    def _extract_entities(self, query: str) -> List[str]:
        class EntityList(BaseModel):
            names: List[str] = Field(description="List of core entities mentioned in the query")

        parser = PydanticOutputParser(pydantic_object=EntityList)
        prompt = ChatPromptTemplate.from_messages([
            ("system", "Extract the key entities (people, organizations, concepts) from the query. Return them as a list of strings."),
            ("human", "Query: {query}\n\n{format_instructions}")
        ])
        
        chain = prompt | self.llm | parser
        try:
            result = chain.invoke({
                "query": query,
                "format_instructions": parser.get_format_instructions()
            })
            return result.names
        except Exception as e:
            print(f"Error extracting entities: {e}")
            return []

    def _synthesize_answer(self, query: str, vector_context: List[str], graph_context: List[str]) -> str:
        context_str = (
            f"Vector Context:\n{'\n'.join(vector_context)}\n\n"
            f"Graph Context:\n{'\n'.join(graph_context)}"
        )
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a helpful assistant answering questions based on the provided context. Combine information from both vector search and knowledge graph context."),
            ("human", "Context:\n{context}\n\nQuestion: {query}")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({
            "context": context_str,
            "query": query
        })
        
        return response.content
