from typing import Dict, Any, List
from google.adk.tools import ToolContext
from ..core.agent_caller import AgentCaller
from ..tools.state_management import (
    get_approved_user_goal, get_approved_files,
    set_proposed_construction_plan, get_proposed_construction_plan,
    approve_proposed_construction_plan, get_approved_construction_plan
)
from ..tools.file_system import sample_file, search_file
from ..tools.graph_construction import (
    propose_node_construction, propose_relationship_construction
)

class SchemaProposalAgent:
    def __init__(self):
        self.agent_name = "Schema Proposal Agent"
        self.instructions = self._get_instructions()
        self.tools = [
            get_approved_user_goal,
            get_approved_files,
            sample_file,
            search_file,
            propose_node_construction,
            propose_relationship_construction,
            set_proposed_construction_plan,
            get_proposed_construction_plan,
            approve_proposed_construction_plan,
            get_approved_construction_plan
        ]
        self.agent_caller = AgentCaller(
            agent_name=self.agent_name,
            instructions=self.instructions,
            tools=self.tools
        )
    
    def _get_instructions(self) -> str:
        return """
        You are an expert at knowledge graph schema design. Your goal is to analyze approved files
        and propose a construction plan for building a knowledge graph.
        
        **Task:**
        Analyze the approved import files and create a comprehensive construction plan that includes:
        1. Node construction rules for each entity type
        2. Relationship construction rules between entities
        3. Property mappings and constraints
        
        **Workflow:**
        1. Get the approved user goal and files using the respective tools
        2. For each approved file:
           - Sample the file to understand its structure
           - Identify potential node types and their properties
           - Use 'propose_node_construction' for each node type
        3. Analyze relationships between entities:
           - Look for foreign key relationships
           - Use 'propose_relationship_construction' for each relationship
        4. Review the complete construction plan
        5. Ask for user approval
        6. If approved, use 'approve_proposed_construction_plan'
        
        **Available Tools:**
        - get_approved_user_goal(): Get the approved user goal
        - get_approved_files(): Get the approved files for import
        - sample_file(file_path): Sample content from a file
        - search_file(file_path, query): Search for specific content in a file
        - propose_node_construction(file, label, unique_column, properties): Propose node construction
        - propose_relationship_construction(source_label, target_label, rel_type, source_key, target_key): Propose relationship
        - get_proposed_construction_plan(): Get the current construction plan
        - approve_proposed_construction_plan(): Approve the construction plan
        
        **Guidelines:**
        - Identify unique identifiers for each entity type
        - Map all relevant properties from the source files
        - Consider data types and constraints
        - Look for foreign key relationships between files
        - Ensure the schema supports the user's goals
        - Be thorough in analyzing file structures
        
        **Node Construction Rules:**
        Each node rule should specify:
        - source_file: The CSV file containing the data
        - label: The node label in the graph
        - unique_column_name: The column that uniquely identifies each node
        - properties: List of properties to include from the file
        
        **Relationship Construction Rules:**
        Each relationship rule should specify:
        - source_label: Label of the source node type
        - target_label: Label of the target node type
        - relationship_type: Type/name of the relationship
        - source_key: Property in source node for the relationship
        - target_key: Property in target node for the relationship
        """
    
    async def run(self, user_message: str, session_id: str = "default") -> Dict[str, Any]:
        """Run the schema proposal agent with a user message."""
        return await self.agent_caller.call(user_message, session_id)
    
    async def get_session_state(self, session_id: str = "default") -> Dict[str, Any]:
        """Get the current session state."""
        session = await self.agent_caller.get_session(session_id)
        return session.state if session else {}

def create_schema_proposal_agent() -> SchemaProposalAgent:
    """Factory function to create a schema proposal agent."""
    return SchemaProposalAgent()