from pathlib import Path
from itertools import islice
from typing import Dict, Any, List
from google.adk.tools import ToolContext
from ..core.graph_db import tool_success, tool_error
from ..config import config

ALL_AVAILABLE_FILES = "all_available_files"
SEARCH_RESULTS = "search_results"

def list_available_files(tool_context: ToolContext) -> Dict[str, Any]:
    """Lists files available for knowledge graph construction.
    All files are relative to the import directory.
    
    Returns:
        dict: A dictionary containing metadata about the content.
                Includes a 'status' key ('success' or 'error').
                If 'success', includes an 'all_available_files' key with list of file names.
                If 'error', includes an 'error_message' key.
    """
    try:
        import_dir = Path(config.get_neo4j_import_dir())
        
        if not import_dir.exists():
            return tool_error(f"Import directory does not exist: {import_dir}")
        
        file_names = [str(x.relative_to(import_dir)) 
                     for x in import_dir.rglob("*") 
                     if x.is_file()]
        
        tool_context.state[ALL_AVAILABLE_FILES] = file_names
        return tool_success(ALL_AVAILABLE_FILES, file_names)
    
    except Exception as e:
        return tool_error(f"Error listing files: {e}")

def sample_file(file_path: str, tool_context: ToolContext) -> Dict[str, Any]:
    """Samples a file by reading its content as text.
    
    Treats any file as text and reads up to a maximum of configured lines.
    
    Args:
      file_path: file to sample, relative to the import directory
      tool_context: ADK tool context
      
    Returns:
        dict: A dictionary containing metadata about the content,
            along with a sampling of the file.
            Includes a 'status' key ('success' or 'error').
            If 'success', includes a 'content' key with textual file content.
            If 'error', includes an 'error_message' key.
    """
    if Path(file_path).is_absolute():
        return tool_error("File path must be relative to the import directory. Make sure the file is from the list of available files.")
    
    import_dir = Path(config.get_neo4j_import_dir())
    full_path_to_file = import_dir / file_path
    
    if not full_path_to_file.exists():
        return tool_error(f"File does not exist in import directory. Make sure {file_path} is from the list of available files.")
    
    try:
        with open(full_path_to_file, 'r', encoding='utf-8') as file:
            lines = list(islice(file, config.max_file_lines))
            content = ''.join(lines)
            return tool_success("content", content)
    
    except Exception as e:
        return tool_error(f"Error reading or processing file {file_path}: {e}")

def search_file(file_path: str, query: str, tool_context: ToolContext) -> Dict[str, Any]:
    """Searches any text file for lines containing the given query string.
    Simple grep-like functionality that works with any text file.
    Search is always case insensitive.
    
    Args:
      file_path: Path to the file, relative to the import directory.
      query: The string to search for.
      tool_context: ADK tool context
    
    Returns:
        dict: A dictionary with 'status' ('success' or 'error').
              If 'success', includes 'search_results' containing 'matching_lines'
              and basic metadata about the search.
              If 'error', includes an 'error_message'.
    """
    import_dir = Path(config.get_neo4j_import_dir())
    p = import_dir / file_path
    
    if not p.exists():
        return tool_error(f"File does not exist: {file_path}")
    if not p.is_file():
        return tool_error(f"Path is not a file: {file_path}")
    
    if not query:
        return tool_success(SEARCH_RESULTS, {
            "metadata": {
                "path": file_path,
                "query": query,
                "lines_found": 0
            },
            "matching_lines": []
        })
    
    matching_lines = []
    search_query = query.lower()
    
    try:
        with open(p, 'r', encoding='utf-8') as file:
            for i, line in enumerate(file, 1):
                line_to_check = line.lower()
                if search_query in line_to_check:
                    matching_lines.append({
                        "line_number": i,
                        "content": line.strip()
                    })
                        
    except Exception as e:
        return tool_error(f"Error reading or searching file {file_path}: {e}")
    
    metadata = {
        "path": file_path,
        "query": query,
        "lines_found": len(matching_lines)
    }
    
    result_data = {
        "metadata": metadata,
        "matching_lines": matching_lines
    }
    
    return tool_success(SEARCH_RESULTS, result_data)

def get_file_context(file_path: str, num_lines: int = 5) -> str:
    """Helper function to extract the first few lines of a file.
    
    Args:
        file_path: Path to the file
        num_lines: Number of lines to extract. Defaults to 5.
    
    Returns:
        str: First few lines of the file
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = []
            for _ in range(num_lines):
                line = f.readline()
                if not line:
                    break
                lines.append(line)
            return "\n".join(lines)
    except Exception as e:
        return f"Error reading file: {e}"