from typing import Dict, Any, List
from google.adk.tools import ToolContext
from ..core.agent_caller import AgentCaller
from ..tools.state_management import (
    get_approved_user_goal, get_approved_files, get_approved_construction_plan
)
from ..tools.graph_construction import (
    create_uniqueness_constraint, construct_domain_graph, correlate_subject_and_domain_nodes
)
from ..core.graph_db import graphdb

class KGConstructionAgent:
    def __init__(self):
        self.agent_name = "Knowledge Graph Construction Agent"
        self.instructions = self._get_instructions()
        self.tools = [
            get_approved_user_goal,
            get_approved_files,
            get_approved_construction_plan,
            create_uniqueness_constraint,
            construct_domain_graph,
            correlate_subject_and_domain_nodes,
            self._clear_graph,
            self._get_graph_stats
        ]
        self.agent_caller = AgentCaller(
            agent_name=self.agent_name,
            instructions=self.instructions,
            tools=self.tools
        )
    
    def _get_instructions(self) -> str:
        return """
        You are an expert at knowledge graph construction. Your goal is to execute the approved
        construction plan and build the knowledge graph in Neo4j.
        
        **Task:**
        Execute the approved construction plan to build a complete knowledge graph by:
        1. Creating uniqueness constraints for all node types
        2. Constructing nodes from approved files
        3. Creating relationships between nodes
        4. Correlating related entities
        
        **Workflow:**
        1. Get the approved construction plan
        2. For each node construction rule:
           - Create uniqueness constraints using 'create_uniqueness_constraint'
           - Construct nodes using 'construct_domain_graph'
        3. For each relationship construction rule:
           - Create relationships between existing nodes
        4. Use 'correlate_subject_and_domain_nodes' for entity correlation
        5. Provide final statistics about the constructed graph
        
        **Available Tools:**
        - get_approved_user_goal(): Get the approved user goal
        - get_approved_files(): Get the approved files
        - get_approved_construction_plan(): Get the approved construction plan
        - create_uniqueness_constraint(label, property): Create uniqueness constraint
        - construct_domain_graph(file_path, label, unique_column, properties): Build nodes from CSV
        - correlate_subject_and_domain_nodes(subject_label, domain_label, threshold): Correlate entities
        
        **Guidelines:**
        - Always create constraints before loading data
        - Follow the construction plan exactly as approved
        - Handle errors gracefully and report issues
        - Provide progress updates during construction
        - Verify data integrity after construction
        - Report final graph statistics
        
        **Construction Order:**
        1. Create all uniqueness constraints first
        2. Load all node types from their respective files
        3. Create explicit relationships based on foreign keys
        4. Perform entity correlation for similar entities
        5. Validate and report final results
        """
    
    def _clear_graph(self, tool_context: ToolContext) -> Dict[str, Any]:
        """Clear all nodes and relationships from the graph."""
        try:
            result = graphdb.send_query("MATCH (n) DETACH DELETE n")
            return {"status": "success", "message": "Graph cleared successfully", "result": result}
        except Exception as e:
            return {"status": "error", "message": f"Failed to clear graph: {str(e)}"}
    
    def _get_graph_stats(self, tool_context: ToolContext) -> Dict[str, Any]:
        """Get statistics about the current graph."""
        try:
            node_count_query = "MATCH (n) RETURN count(n) as node_count"
            rel_count_query = "MATCH ()-[r]->() RETURN count(r) as relationship_count"
            label_query = "CALL db.labels() YIELD label RETURN collect(label) as labels"
            rel_type_query = "CALL db.relationshipTypes() YIELD relationshipType RETURN collect(relationshipType) as relationship_types"
            
            node_count = graphdb.send_query(node_count_query)[0]['node_count']
            rel_count = graphdb.send_query(rel_count_query)[0]['relationship_count']
            labels = graphdb.send_query(label_query)[0]['labels']
            rel_types = graphdb.send_query(rel_type_query)[0]['relationship_types']
            
            return {
                "status": "success",
                "node_count": node_count,
                "relationship_count": rel_count,
                "node_labels": labels,
                "relationship_types": rel_types
            }
        except Exception as e:
            return {"status": "error", "message": f"Failed to get graph stats: {str(e)}"}
    
    async def run(self, user_message: str, session_id: str = "default") -> Dict[str, Any]:
        """Run the KG construction agent with a user message."""
        return await self.agent_caller.call(user_message, session_id)
    
    async def get_session_state(self, session_id: str = "default") -> Dict[str, Any]:
        """Get the current session state."""
        session = await self.agent_caller.get_session(session_id)
        return session.state if session else {}

def create_kg_construction_agent() -> KGConstructionAgent:
    """Factory function to create a KG construction agent."""
    return KGConstructionAgent()