from google.adk.tools import ToolContext
from typing import Dict, Any, List, Optional
from ..core.graph_db import tool_success, tool_error

APPROVED_USER_GOAL = "approved_user_goal"
SUGGESTED_USER_GOAL = "suggested_user_goal"
APPROVED_FILES = "approved_files"
SUGGESTED_FILES = "suggested_files"
PROPOSED_CONSTRUCTION_PLAN = "proposed_construction_plan"
APPROVED_CONSTRUCTION_PLAN = "approved_construction_plan"
APPROVED_ENTITIES = "approved_entities"
APPROVED_FACT_TYPES = "approved_fact_types"

def set_user_goal(goal_type: str, description: str, tool_context: ToolContext) -> Dict[str, Any]:
    """Set the user goal for knowledge graph construction.
    
    Args:
        goal_type: Type of knowledge graph (e.g., 'domain', 'product', 'supply_chain')
        description: Description of the graph purpose
        tool_context: ADK tool context
    
    Returns:
        Dict containing status and goal information
    """
    user_goal = {
        "goal_type": goal_type,
        "description": description
    }
    tool_context.state[SUGGESTED_USER_GOAL] = user_goal
    return tool_success(SUGGESTED_USER_GOAL, user_goal)

def get_user_goal(tool_context: ToolContext) -> Dict[str, Any]:
    """Get the current user goal."""
    goal = tool_context.state.get(SUGGESTED_USER_GOAL)
    if not goal:
        return tool_error("No user goal has been set")
    return tool_success(SUGGESTED_USER_GOAL, goal)

def approve_user_goal(tool_context: ToolContext) -> Dict[str, Any]:
    """Approve the suggested user goal."""
    suggested_goal = tool_context.state.get(SUGGESTED_USER_GOAL)
    if not suggested_goal:
        return tool_error("No user goal to approve")
    
    tool_context.state[APPROVED_USER_GOAL] = suggested_goal
    return tool_success(APPROVED_USER_GOAL, suggested_goal)

def get_approved_user_goal(tool_context: ToolContext) -> Dict[str, Any]:
    """Get the approved user goal."""
    goal = tool_context.state.get(APPROVED_USER_GOAL)
    if not goal:
        return tool_error("No approved user goal found")
    return tool_success(APPROVED_USER_GOAL, goal)

def set_suggested_files(suggested_files: List[str], tool_context: ToolContext) -> Dict[str, Any]:
    """Set the suggested files for data import.
    
    Args:
        suggested_files: List of file paths to suggest
        tool_context: ADK tool context
    
    Returns:
        Dict containing status and file list
    """
    tool_context.state[SUGGESTED_FILES] = suggested_files
    return tool_success(SUGGESTED_FILES, suggested_files)

def get_suggested_files(tool_context: ToolContext) -> Dict[str, Any]:
    """Get the suggested files."""
    files = tool_context.state.get(SUGGESTED_FILES, [])
    return tool_success(SUGGESTED_FILES, files)

def approve_suggested_files(tool_context: ToolContext) -> Dict[str, Any]:
    """Approve the suggested files."""
    suggested_files = tool_context.state.get(SUGGESTED_FILES)
    if not suggested_files:
        return tool_error("No files to approve")
    
    tool_context.state[APPROVED_FILES] = suggested_files
    return tool_success(APPROVED_FILES, suggested_files)

def get_approved_files(tool_context: ToolContext) -> Dict[str, Any]:
    """Get the approved files."""
    files = tool_context.state.get(APPROVED_FILES)
    if not files:
        return tool_error("No approved files found")
    return tool_success(APPROVED_FILES, files)

def set_proposed_construction_plan(plan: Dict[str, Any], tool_context: ToolContext) -> Dict[str, Any]:
    """Set the proposed construction plan."""
    tool_context.state[PROPOSED_CONSTRUCTION_PLAN] = plan
    return tool_success(PROPOSED_CONSTRUCTION_PLAN, plan)

def get_proposed_construction_plan(tool_context: ToolContext) -> Dict[str, Any]:
    """Get the proposed construction plan."""
    plan = tool_context.state.get(PROPOSED_CONSTRUCTION_PLAN, {})
    return tool_success(PROPOSED_CONSTRUCTION_PLAN, plan)

def approve_proposed_construction_plan(tool_context: ToolContext) -> Dict[str, Any]:
    """Approve the proposed construction plan."""
    proposed_plan = tool_context.state.get(PROPOSED_CONSTRUCTION_PLAN)
    if not proposed_plan:
        return tool_error("No construction plan to approve")
    
    tool_context.state[APPROVED_CONSTRUCTION_PLAN] = proposed_plan
    return tool_success(APPROVED_CONSTRUCTION_PLAN, proposed_plan)

def get_approved_construction_plan(tool_context: ToolContext) -> Dict[str, Any]:
    """Get the approved construction plan."""
    plan = tool_context.state.get(APPROVED_CONSTRUCTION_PLAN)
    if not plan:
        return tool_error("No approved construction plan found")
    return tool_success(APPROVED_CONSTRUCTION_PLAN, plan)

def set_approved_entities(entities: List[str], tool_context: ToolContext) -> Dict[str, Any]:
    """Set the approved entities for extraction."""
    tool_context.state[APPROVED_ENTITIES] = entities
    return tool_success(APPROVED_ENTITIES, entities)

def get_approved_entities(tool_context: ToolContext) -> Dict[str, Any]:
    """Get the approved entities."""
    entities = tool_context.state.get(APPROVED_ENTITIES, [])
    return tool_success(APPROVED_ENTITIES, entities)

def set_approved_fact_types(fact_types: Dict[str, Any], tool_context: ToolContext) -> Dict[str, Any]:
    """Set the approved fact types for relationships."""
    tool_context.state[APPROVED_FACT_TYPES] = fact_types
    return tool_success(APPROVED_FACT_TYPES, fact_types)

def get_approved_fact_types(tool_context: ToolContext) -> Dict[str, Any]:
    """Get the approved fact types."""
    fact_types = tool_context.state.get(APPROVED_FACT_TYPES, {})
    return tool_success(APPROVED_FACT_TYPES, fact_types)