from typing import List
from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from neo4j import GraphDatabase
from app.core.config import settings

class EntityRelationship(BaseModel):
    subject: str = Field(description="The source entity")
    predicate: str = Field(description="The relationship type between the subject and object")
    object: str = Field(description="The target entity")

class GraphService:
    def __init__(self):
        self._driver = GraphDatabase.driver(
            settings.NEO4J_URI, 
            auth=(settings.NEO4J_USERNAME, settings.NEO4J_PASSWORD)
        )
        self.llm = ChatOpenAI(model="gpt-4o-mini", api_key=settings.OPENAI_API_KEY)
        self.parser = PydanticOutputParser(pydantic_object=EntityRelationship)

    def close(self):
        self._driver.close()

    def extract_and_store(self, text: str):
        # 1. Extract relationships using LLM
        relationships = self._extract_relationships(text)
        
        # 2. Store in Neo4j
        with self._driver.session() as session:
            for rel in relationships:
                session.execute_write(self._create_relationship, rel)
        
        return relationships

    def _extract_relationships(self, text: str) -> List[EntityRelationship]:
        # Define a wrapper model to extract a list of relationships
        class RelationshipList(BaseModel):
            relationships: List[EntityRelationship]

        parser = PydanticOutputParser(pydantic_object=RelationshipList)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are an expert at extracting knowledge graph relationships from text. Extract all meaningful subject-predicate-object relationships."),
            ("human", "Text: {text}\n\n{format_instructions}")
        ])

        chain = prompt | self.llm | parser
        
        try:
            result = chain.invoke({
                "text": text,
                "format_instructions": parser.get_format_instructions()
            })
            return result.relationships
        except Exception as e:
            print(f"Error extracting relationships: {e}")
            return []

    @staticmethod
    def _create_relationship(tx, rel: EntityRelationship):
        query = (
            "MERGE (a:Entity {name: $subject}) "
            "MERGE (b:Entity {name: $object}) "
            "MERGE (a)-[r:RELATED {type: $predicate}]->(b) "
            "RETURN type(r)"
        )
        tx.run(query, subject=rel.subject, predicate=rel.predicate, object=rel.object)

    def get_neighborhood(self, entity_name: str, limit: int = 10):
        with self._driver.session() as session:
            result = session.run(
                "MATCH (a:Entity {name: $name})-[r]->(b) "
                "RETURN a.name as subject, r.type as predicate, b.name as object "
                "LIMIT $limit",
                name=entity_name, limit=limit
            )
            return [
                f"{record['subject']} -> {record['predicate']} -> {record['object']}"
                for record in result
            ]
