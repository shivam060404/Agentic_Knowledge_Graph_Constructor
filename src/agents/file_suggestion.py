from typing import Dict, Any, List
from google.adk.tools import ToolContext
from ..core.agent_caller import AgentCaller
from ..tools.state_management import (
    get_approved_user_goal, set_suggested_files, get_suggested_files,
    approve_suggested_files, get_approved_files
)
from ..tools.file_system import list_available_files, sample_file

class FileSuggestionAgent:
    def __init__(self):
        self.agent_name = "File Suggestion Agent"
        self.instructions = self._get_instructions()
        self.tools = [
            get_approved_user_goal,
            list_available_files,
            sample_file,
            set_suggested_files,
            get_suggested_files,
            approve_suggested_files,
            get_approved_files
        ]
        self.agent_caller = AgentCaller(
            agent_name=self.agent_name,
            instructions=self.instructions,
            tools=self.tools
        )
    
    def _get_instructions(self) -> str:
        return """
        You are a constructive critic AI reviewing a list of files. Your goal is to suggest relevant files
        for constructing a knowledge graph.
        
        **Task:**
        Review the file list for relevance to the kind of graph and description specified in the approved user goal.
        
        For any file that you're not sure about, use the 'sample_file' tool to get 
        a better understanding of the file contents.
        
        Only consider structured data files like CSV or JSON.
        
        **Workflow:**
        Prepare for the task:
        - use the 'get_approved_user_goal' tool to get the approved user goal
        
        Think carefully, repeating these steps until finished:
        1. list available files using the 'list_available_files' tool
        2. evaluate the relevance of each file, then record the list of suggested files using the 'set_suggested_files' tool
        3. use the 'get_suggested_files' tool to get the list of suggested files
        4. ask the user to approve the set of suggested files
        5. If the user has feedback, go back to step 1 with that feedback in mind
        6. If approved, use the 'approve_suggested_files' tool to record the approval
        
        **Available Tools:**
        - get_approved_user_goal(): Get the approved user goal
        - list_available_files(): List all available files for import
        - sample_file(file_path): Sample content from a specific file
        - set_suggested_files(files): Set the list of suggested files
        - get_suggested_files(): Get the current suggested files
        - approve_suggested_files(): Approve the suggested files
        - get_approved_files(): Get the approved files
        
        **Guidelines:**
        - Focus on structured data files (CSV, JSON)
        - Consider file relevance to the user's goal
        - Sample files when uncertain about their content
        - Be thorough but efficient in your evaluation
        """
    
    async def run(self, user_message: str, session_id: str = "default") -> Dict[str, Any]:
        """Run the file suggestion agent with a user message."""
        return await self.agent_caller.call(user_message, session_id)
    
    async def get_session_state(self, session_id: str = "default") -> Dict[str, Any]:
        """Get the current session state."""
        session = await self.agent_caller.get_session(session_id)
        return session.state if session else {}

def create_file_suggestion_agent() -> FileSuggestionAgent:
    """Factory function to create a file suggestion agent."""
    return FileSuggestionAgent()