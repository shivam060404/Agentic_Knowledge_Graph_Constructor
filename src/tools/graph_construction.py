from typing import Dict, Any, List, Optional
from google.adk.tools import ToolContext
from ..core.graph_db import graphdb, tool_success, tool_error
from ..tools.state_management import (
    PROPOSED_CONSTRUCTION_PLAN, NODE_CONSTRUCTION, RELATIONSHIP_CONSTRUCTION,
    get_approved_construction_plan, get_approved_files
)
import os
from pathlib import Path
from ..config import config

NODE_CONSTRUCTION = "node_construction"
RELATIONSHIP_CONSTRUCTION = "relationship_construction"

def propose_node_construction(
    approved_file: str,
    proposed_label: str, 
    unique_column_name: str,
    proposed_properties: List[str],
    tool_context: ToolContext
) -> Dict[str, Any]:
    """Propose a node construction rule.
    
    Args:
        approved_file: The file to use for node construction
        proposed_label: The label for the nodes
        unique_column_name: The column to use as unique identifier
        proposed_properties: List of properties to include
        tool_context: ADK tool context
    
    Returns:
        Dict containing the node construction rule
    """
    from .file_system import search_file
    
    search_results = search_file(approved_file, unique_column_name, tool_context)
    if search_results["status"] == "error":
        return search_results
    if search_results["search_results"]["metadata"]["lines_found"] == 0:
        return tool_error(f"{approved_file} does not have the column {unique_column_name}. Check the file content and try again.")
    
    construction_plan = tool_context.state.get(PROPOSED_CONSTRUCTION_PLAN, {})
    node_construction_rule = {
        "construction_type": "node",
        "source_file": approved_file,
        "label": proposed_label,
        "unique_column_name": unique_column_name,
        "properties": proposed_properties
    }
    construction_plan[proposed_label] = node_construction_rule
    tool_context.state[PROPOSED_CONSTRUCTION_PLAN] = construction_plan
    
    return tool_success(NODE_CONSTRUCTION, node_construction_rule)

def propose_relationship_construction(
    source_label: str,
    target_label: str,
    relationship_type: str,
    source_key: str,
    target_key: str,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """Propose a relationship construction rule.
    
    Args:
        source_label: Label of the source node
        target_label: Label of the target node
        relationship_type: Type of relationship
        source_key: Key in source node for relationship
        target_key: Key in target node for relationship
        tool_context: ADK tool context
    
    Returns:
        Dict containing the relationship construction rule
    """
    construction_plan = tool_context.state.get(PROPOSED_CONSTRUCTION_PLAN, {})
    
    if source_label not in construction_plan:
        return tool_error(f"Source label {source_label} not found in construction plan")
    if target_label not in construction_plan:
        return tool_error(f"Target label {target_label} not found in construction plan")
    
    relationship_key = f"{source_label}_{relationship_type}_{target_label}"
    relationship_construction_rule = {
        "construction_type": "relationship",
        "source_label": source_label,
        "target_label": target_label,
        "relationship_type": relationship_type,
        "source_key": source_key,
        "target_key": target_key
    }
    
    construction_plan[relationship_key] = relationship_construction_rule
    tool_context.state[PROPOSED_CONSTRUCTION_PLAN] = construction_plan
    
    return tool_success(RELATIONSHIP_CONSTRUCTION, relationship_construction_rule)

def create_uniqueness_constraint(label: str, property_name: str) -> Dict[str, Any]:
    """Create a uniqueness constraint in Neo4j.
    
    Args:
        label: Node label
        property_name: Property to constrain
    
    Returns:
        Dict with operation result
    """
    query = f"CREATE CONSTRAINT IF NOT EXISTS FOR (n:{label}) REQUIRE n.{property_name} IS UNIQUE"
    return graphdb.send_query(query)

def construct_domain_graph(tool_context: ToolContext) -> Dict[str, Any]:
    """Construct the domain graph from CSV files according to the construction plan.
    
    Args:
        tool_context: ADK tool context
    
    Returns:
        Dict with construction results
    """
    construction_plan_result = get_approved_construction_plan(tool_context)
    if construction_plan_result["status"] == "error":
        return construction_plan_result
    
    construction_plan = construction_plan_result["approved_construction_plan"]
    results = []
    
    for label, rule in construction_plan.items():
        if rule["construction_type"] == "node":
            result = _construct_nodes(rule)
            results.append(result)
        elif rule["construction_type"] == "relationship":
            result = _construct_relationships(rule)
            results.append(result)
    
    return tool_success("construction_results", results)

def _construct_nodes(rule: Dict[str, Any]) -> Dict[str, Any]:
    """Construct nodes from a CSV file."""
    label = rule["label"]
    source_file = rule["source_file"]
    unique_column = rule["unique_column_name"]
    properties = rule["properties"]
    
    create_uniqueness_constraint(label, unique_column)
    
    properties_str = ", ".join([f"n.{prop} = row.{prop}" for prop in properties])
    
    query = f"""
    LOAD CSV WITH HEADERS FROM 'file:///{source_file}' AS row
    MERGE (n:{label} {{{unique_column}: row.{unique_column}}})
    SET {properties_str}
    """
    
    return graphdb.send_query(query)

def _construct_relationships(rule: Dict[str, Any]) -> Dict[str, Any]:
    """Construct relationships between nodes."""
    source_label = rule["source_label"]
    target_label = rule["target_label"]
    relationship_type = rule["relationship_type"]
    source_key = rule["source_key"]
    target_key = rule["target_key"]
    
    query = f"""
    MATCH (source:{source_label}), (target:{target_label})
    WHERE source.{source_key} = target.{target_key}
    MERGE (source)-[:{relationship_type}]->(target)
    """
    
    return graphdb.send_query(query)

def load_product_nodes() -> Dict[str, Any]:
    """Load product nodes from the domain graph."""
    query = """
    MATCH (p:Product)
    RETURN p.product_id as product_id, p.product_name as product_name
    LIMIT 10
    """
    return graphdb.send_query(query)

def correlate_subject_and_domain_nodes(
    subject_label: str,
    domain_label: str,
    correlation_strategy: str = "name_similarity"
) -> Dict[str, Any]:
    """Correlate entities in the subject graph with nodes in the domain graph.
    
    Args:
        subject_label: Label of entities in subject graph
        domain_label: Label of nodes in domain graph
        correlation_strategy: Strategy for correlation
    
    Returns:
        Dict with correlation results
    """
    if correlation_strategy == "name_similarity":
        query = f"""
        MATCH (subject:`__Entity__`:{subject_label})
        MATCH (domain:{domain_label})
        WHERE apoc.text.levenshteinSimilarity(toLower(subject.name), toLower(domain.name)) > 0.8
        MERGE (subject)-[:REFERS_TO]->(domain)
        RETURN count(*) as correlations_created
        """
    else:
        return tool_error(f"Unknown correlation strategy: {correlation_strategy}")
    
    return graphdb.send_query(query)