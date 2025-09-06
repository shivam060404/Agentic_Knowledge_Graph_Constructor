from google.adk.agents import Agent
from google.adk.sessions import InMemorySessionService
from google.adk.runners import Runner
from google.adk.tools import ToolContext
from typing import Dict, Any, List, Callable, Optional
import logging
from .llm_clients import llm_client

logger = logging.getLogger(__name__)

class AgentCaller:
    def __init__(self, agent_name: str, instructions: str, tools: List[Callable]):
        self.agent_name = agent_name
        self.instructions = instructions
        self.tools = tools
        self.session_service = InMemorySessionService()
        self.agent = None
        self.runner = None
        self._setup_agent()
    
    def _setup_agent(self):
        try:
            self.agent = Agent(
                model=llm_client.client,
                instructions=self.instructions,
                tools=self.tools
            )
            
            self.runner = Runner(
                agent=self.agent,
                session_service=self.session_service
            )
            logger.info(f"Agent '{self.agent_name}' initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize agent '{self.agent_name}': {e}")
            raise
    
    async def call(self, message: str, session_id: Optional[str] = None) -> Dict[str, Any]:
        try:
            if not session_id:
                session_id = "default"
            
            response = await self.runner.run(
                session_id=session_id,
                user_message=message
            )
            
            return {
                "status": "success",
                "response": response,
                "session_id": session_id
            }
        except Exception as e:
            logger.error(f"Agent call failed: {e}")
            return {
                "status": "error",
                "error_message": str(e)
            }
    
    async def get_session(self, session_id: Optional[str] = None) -> Any:
        try:
            if not session_id:
                session_id = "default"
            return await self.session_service.get_session(session_id)
        except Exception as e:
            logger.error(f"Failed to get session: {e}")
            raise
    
    def get_session_state(self, session_id: Optional[str] = None) -> Dict[str, Any]:
        try:
            if not session_id:
                session_id = "default"
            session = self.session_service.get_session_sync(session_id)
            return session.state if session else {}
        except Exception as e:
            logger.error(f"Failed to get session state: {e}")
            return {}