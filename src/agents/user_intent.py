from typing import Dict, Any, List
from google.adk.tools import ToolContext
from ..core.agent_caller import AgentCaller
from ..tools.state_management import (
    set_user_goal, get_user_goal, approve_user_goal, get_approved_user_goal
)
from ..core.graph_db import graphdb

class UserIntentAgent:
    def __init__(self):
        self.agent_name = "User Intent Agent"
        self.instructions = self._get_instructions()
        self.tools = [
            set_user_goal,
            get_user_goal, 
            approve_user_goal,
            get_approved_user_goal,
            self._test_neo4j_connection
        ]
        self.agent_caller = AgentCaller(
            agent_name=self.agent_name,
            instructions=self.instructions,
            tools=self.tools
        )
    
    def _get_instructions(self) -> str:
        agent_role_and_goal = """
        You are an expert at knowledge graph use cases. 
        Your primary goal is to help the user come up with a knowledge graph use case.
        """
        
        agent_conversational_hints = """
        Be conversational and helpful. Ask clarifying questions to understand what the user wants to achieve.
        Focus on understanding the domain, the types of entities and relationships they want to model,
        and the specific use cases they have in mind.
        """
        
        agent_task_instructions = """
        **Task:**
        Help the user define their knowledge graph goals by:
        1. Understanding their domain and use case
        2. Identifying the type of knowledge graph they need
        3. Clarifying the purpose and expected outcomes
        4. Setting and getting approval for the user goal
        
        **Workflow:**
        1. Engage with the user to understand their needs
        2. Use 'set_user_goal' to propose a goal based on the conversation
        3. Use 'get_user_goal' to review the proposed goal
        4. Ask the user for approval
        5. If approved, use 'approve_user_goal' to finalize
        6. Use 'get_approved_user_goal' to confirm the final goal
        
        **Available Tools:**
        - set_user_goal(goal_type, description): Set a proposed user goal
        - get_user_goal(): Get the current proposed goal
        - approve_user_goal(): Approve the proposed goal
        - get_approved_user_goal(): Get the approved goal
        """
        
        return f"{agent_role_and_goal}\n{agent_conversational_hints}\n{agent_task_instructions}"
    
    def _test_neo4j_connection(self, tool_context: ToolContext) -> Dict[str, Any]:
        """Test the connection to Neo4j database."""
        return graphdb.send_query("RETURN 'Neo4j is Ready!' as message")
    
    async def run(self, user_message: str, session_id: str = "default") -> Dict[str, Any]:
        """Run the user intent agent with a user message."""
        return await self.agent_caller.call(user_message, session_id)
    
    async def get_session_state(self, session_id: str = "default") -> Dict[str, Any]:
        """Get the current session state."""
        session = await self.agent_caller.get_session(session_id)
        return session.state if session else {}

def create_user_intent_agent() -> UserIntentAgent:
    """Factory function to create a user intent agent."""
    return UserIntentAgent()