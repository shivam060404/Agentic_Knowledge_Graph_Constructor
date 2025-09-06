import asyncio
from typing import Dict, Any, Optional
from ..agents.user_intent import create_user_intent_agent
from ..agents.file_suggestion import create_file_suggestion_agent
from ..agents.schema_proposal import create_schema_proposal_agent
from ..agents.kg_construction import create_kg_construction_agent
from ..agents.unstructured_schema import create_unstructured_schema_agent
from ..core.graph_db import graphdb
from ..config import Config

class KnowledgeGraphOrchestrator:
    """Main orchestrator for the knowledge graph construction pipeline."""
    
    def __init__(self):
        self.config = Config()
        self.session_id = "main_session"
        
        # Initialize agents
        self.user_intent_agent = create_user_intent_agent()
        self.file_suggestion_agent = create_file_suggestion_agent()
        self.schema_proposal_agent = create_schema_proposal_agent()
        self.kg_construction_agent = create_kg_construction_agent()
        self.unstructured_schema_agent = create_unstructured_schema_agent()
        
        # Pipeline state
        self.current_step = 0
        self.pipeline_steps = [
            "user_intent",
            "file_suggestion", 
            "schema_proposal",
            "kg_construction",
            "unstructured_processing"
        ]
    
    async def initialize(self) -> Dict[str, Any]:
        """Initialize the orchestrator and test connections."""
        try:
            # Test Neo4j connection
            test_result = graphdb.test_connection()
            if not test_result.get("success"):
                return {
                    "status": "error",
                    "message": "Failed to connect to Neo4j database",
                    "details": test_result
                }
            
            return {
                "status": "success",
                "message": "Orchestrator initialized successfully",
                "neo4j_status": "connected",
                "pipeline_steps": self.pipeline_steps
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Failed to initialize orchestrator: {str(e)}"
            }
    
    async def run_full_pipeline(self, initial_user_input: str) -> Dict[str, Any]:
        """Run the complete knowledge graph construction pipeline."""
        results = {
            "pipeline_status": "running",
            "steps_completed": [],
            "current_step": None,
            "results": {}
        }
        
        try:
            # Step 1: User Intent
            print("\n=== Step 1: Understanding User Intent ===")
            results["current_step"] = "user_intent"
            intent_result = await self.user_intent_agent.run(
                f"Help me define my knowledge graph goals. {initial_user_input}",
                self.session_id
            )
            results["results"]["user_intent"] = intent_result
            results["steps_completed"].append("user_intent")
            print(f"User intent result: {intent_result.get('content', 'No content')}")
            
            # Step 2: File Suggestion
            print("\n=== Step 2: Suggesting Relevant Files ===")
            results["current_step"] = "file_suggestion"
            file_result = await self.file_suggestion_agent.run(
                "Please analyze the available files and suggest which ones are relevant for building the knowledge graph.",
                self.session_id
            )
            results["results"]["file_suggestion"] = file_result
            results["steps_completed"].append("file_suggestion")
            print(f"File suggestion result: {file_result.get('content', 'No content')}")
            
            # Step 3: Schema Proposal
            print("\n=== Step 3: Proposing Knowledge Graph Schema ===")
            results["current_step"] = "schema_proposal"
            schema_result = await self.schema_proposal_agent.run(
                "Please analyze the approved files and create a comprehensive construction plan for the knowledge graph.",
                self.session_id
            )
            results["results"]["schema_proposal"] = schema_result
            results["steps_completed"].append("schema_proposal")
            print(f"Schema proposal result: {schema_result.get('content', 'No content')}")
            
            # Step 4: Knowledge Graph Construction
            print("\n=== Step 4: Constructing Knowledge Graph ===")
            results["current_step"] = "kg_construction"
            construction_result = await self.kg_construction_agent.run(
                "Please execute the approved construction plan and build the knowledge graph.",
                self.session_id
            )
            results["results"]["kg_construction"] = construction_result
            results["steps_completed"].append("kg_construction")
            print(f"KG construction result: {construction_result.get('content', 'No content')}")
            
            # Step 5: Unstructured Data Processing (if applicable)
            print("\n=== Step 5: Processing Unstructured Data ===")
            results["current_step"] = "unstructured_processing"
            unstructured_result = await self.unstructured_schema_agent.run(
                "Please process any unstructured data files and extract relevant knowledge.",
                self.session_id
            )
            results["results"]["unstructured_processing"] = unstructured_result
            results["steps_completed"].append("unstructured_processing")
            print(f"Unstructured processing result: {unstructured_result.get('content', 'No content')}")
            
            results["pipeline_status"] = "completed"
            results["current_step"] = None
            
            return results
            
        except Exception as e:
            results["pipeline_status"] = "error"
            results["error"] = str(e)
            return results
    
    async def run_step(self, step_name: str, user_input: str) -> Dict[str, Any]:
        """Run a specific step in the pipeline."""
        try:
            if step_name == "user_intent":
                return await self.user_intent_agent.run(user_input, self.session_id)
            elif step_name == "file_suggestion":
                return await self.file_suggestion_agent.run(user_input, self.session_id)
            elif step_name == "schema_proposal":
                return await self.schema_proposal_agent.run(user_input, self.session_id)
            elif step_name == "kg_construction":
                return await self.kg_construction_agent.run(user_input, self.session_id)
            elif step_name == "unstructured_processing":
                return await self.unstructured_schema_agent.run(user_input, self.session_id)
            else:
                return {
                    "status": "error",
                    "message": f"Unknown step: {step_name}",
                    "available_steps": self.pipeline_steps
                }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Failed to run step {step_name}: {str(e)}"
            }
    
    async def get_pipeline_status(self) -> Dict[str, Any]:
        """Get the current status of the pipeline."""
        try:
            # Get session states from all agents
            states = {}
            for agent_name, agent in [
                ("user_intent", self.user_intent_agent),
                ("file_suggestion", self.file_suggestion_agent),
                ("schema_proposal", self.schema_proposal_agent),
                ("kg_construction", self.kg_construction_agent),
                ("unstructured_schema", self.unstructured_schema_agent)
            ]:
                try:
                    state = await agent.get_session_state(self.session_id)
                    states[agent_name] = state
                except Exception as e:
                    states[agent_name] = {"error": str(e)}
            
            return {
                "status": "success",
                "current_step": self.current_step,
                "pipeline_steps": self.pipeline_steps,
                "agent_states": states
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Failed to get pipeline status: {str(e)}"
            }
    
    async def reset_pipeline(self) -> Dict[str, Any]:
        """Reset the pipeline to start fresh."""
        try:
            self.current_step = 0
            # Note: In a real implementation, you might want to clear session states
            return {
                "status": "success",
                "message": "Pipeline reset successfully"
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Failed to reset pipeline: {str(e)}"
            }

def create_orchestrator() -> KnowledgeGraphOrchestrator:
    """Factory function to create a knowledge graph orchestrator."""
    return KnowledgeGraphOrchestrator()