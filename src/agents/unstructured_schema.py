from typing import Dict, Any, List
from google.adk.tools import ToolContext
from ..core.agent_caller import AgentCaller
from ..tools.state_management import (
    get_approved_user_goal, set_approved_entities, get_approved_entities,
    set_approved_fact_types, get_approved_fact_types
)
from ..tools.file_system import list_available_files, sample_file, search_file
from ..core.graph_db import graphdb

class UnstructuredSchemaAgent:
    def __init__(self):
        self.agent_name = "Unstructured Schema Agent"
        self.instructions = self._get_instructions()
        self.tools = [
            get_approved_user_goal,
            list_available_files,
            sample_file,
            search_file,
            set_approved_entities,
            get_approved_entities,
            set_approved_fact_types,
            get_approved_fact_types,
            self._extract_entities_from_text,
            self._create_knowledge_graph_from_text
        ]
        self.agent_caller = AgentCaller(
            agent_name=self.agent_name,
            instructions=self.instructions,
            tools=self.tools
        )
    
    def _get_instructions(self) -> str:
        return """
        You are an expert at extracting structured knowledge from unstructured text data.
        Your goal is to analyze unstructured files (like markdown, text) and extract entities
        and relationships to build a knowledge graph.
        
        **Task:**
        Process unstructured data files to:
        1. Identify and extract relevant entities
        2. Define fact types (relationships) between entities
        3. Create a knowledge graph from the extracted information
        
        **Workflow:**
        1. Get the approved user goal to understand the context
        2. List and analyze available unstructured files
        3. Sample files to understand their content and structure
        4. Extract entities and define entity types
        5. Define fact types (relationships) between entities
        6. Create the knowledge graph from the extracted information
        
        **Available Tools:**
        - get_approved_user_goal(): Get the approved user goal
        - list_available_files(): List all available files
        - sample_file(file_path): Sample content from a file
        - search_file(file_path, query): Search for specific content in a file
        - set_approved_entities(entities): Set the approved entity types
        - get_approved_entities(): Get the approved entity types
        - set_approved_fact_types(fact_types): Set the approved fact types
        - get_approved_fact_types(): Get the approved fact types
        
        **Guidelines:**
        - Focus on unstructured files like .md, .txt files
        - Extract meaningful entities relevant to the user's goal
        - Define clear relationships between entities
        - Consider named entities, concepts, and their connections
        - Use natural language processing concepts for extraction
        - Ensure extracted knowledge aligns with the user's objectives
        
        **Entity Types:**
        Define entity types such as:
        - Person, Organization, Location
        - Product, Service, Feature
        - Concept, Topic, Category
        - Event, Process, Action
        
        **Fact Types (Relationships):**
        Define relationship types such as:
        - MENTIONS, DESCRIBES, CONTAINS
        - RELATES_TO, PART_OF, INSTANCE_OF
        - CREATED_BY, USED_BY, ASSOCIATED_WITH
        """
    
    def _extract_entities_from_text(self, tool_context: ToolContext, file_path: str, entity_types: List[str]) -> Dict[str, Any]:
        """Extract entities from text file based on specified entity types."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Simple entity extraction logic
            # In a real implementation, you would use NLP libraries like spaCy or NLTK
            entities = []
            lines = content.split('\n')
            
            for line in lines:
                line = line.strip()
                if line and not line.startswith('#'):
                    # Extract potential entities (this is a simplified approach)
                    words = line.split()
                    for word in words:
                        if word.istitle() and len(word) > 2:
                            entities.append({
                                "text": word,
                                "type": "ENTITY",
                                "source_file": file_path,
                                "context": line
                            })
            
            return {
                "status": "success",
                "entities": entities[:50],  # Limit to first 50 entities
                "total_found": len(entities)
            }
        except Exception as e:
            return {"status": "error", "message": f"Failed to extract entities: {str(e)}"}
    
    def _create_knowledge_graph_from_text(self, tool_context: ToolContext, file_path: str) -> Dict[str, Any]:
        """Create knowledge graph nodes and relationships from text content."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Create a document node
            doc_query = """
            MERGE (d:Document {path: $file_path})
            SET d.content = $content,
                d.created_at = datetime()
            RETURN d
            """
            
            result = graphdb.send_query(doc_query, {
                "file_path": file_path,
                "content": content[:1000]  # Limit content size
            })
            
            # Extract and create entity nodes (simplified)
            lines = content.split('\n')
            entities_created = 0
            
            for i, line in enumerate(lines[:20]):  # Process first 20 lines
                line = line.strip()
                if line and not line.startswith('#'):
                    entity_query = """
                    MERGE (e:TextEntity {content: $content})
                    SET e.line_number = $line_number,
                        e.source_file = $file_path
                    WITH e
                    MATCH (d:Document {path: $file_path})
                    MERGE (d)-[:CONTAINS]->(e)
                    RETURN e
                    """
                    
                    graphdb.send_query(entity_query, {
                        "content": line,
                        "line_number": i + 1,
                        "file_path": file_path
                    })
                    entities_created += 1
            
            return {
                "status": "success",
                "document_created": True,
                "entities_created": entities_created,
                "file_path": file_path
            }
        except Exception as e:
            return {"status": "error", "message": f"Failed to create knowledge graph: {str(e)}"}
    
    async def run(self, user_message: str, session_id: str = "default") -> Dict[str, Any]:
        """Run the unstructured schema agent with a user message."""
        return await self.agent_caller.call(user_message, session_id)
    
    async def get_session_state(self, session_id: str = "default") -> Dict[str, Any]:
        """Get the current session state."""
        session = await self.agent_caller.get_session(session_id)
        return session.state if session else {}

def create_unstructured_schema_agent() -> UnstructuredSchemaAgent:
    """Factory function to create an unstructured schema agent."""
    return UnstructuredSchemaAgent()