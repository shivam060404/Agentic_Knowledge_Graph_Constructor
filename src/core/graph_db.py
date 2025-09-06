from neo4j import GraphDatabase
from typing import Dict, Any, List, Optional
import logging
from ..config import config

logger = logging.getLogger(__name__)

class GraphDB:
    def __init__(self):
        self.driver = None
        self.connect()
    
    def connect(self):
        try:
            self.driver = GraphDatabase.driver(
                config.neo4j_uri,
                auth=(config.neo4j_username, config.neo4j_password)
            )
            self.driver.verify_connectivity()
            logger.info("Connected to Neo4j database")
        except Exception as e:
            logger.error(f"Failed to connect to Neo4j: {e}")
            raise
    
    def close(self):
        if self.driver:
            self.driver.close()
    
    def send_query(self, query: str, parameters: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        try:
            with self.driver.session(database=config.neo4j_database) as session:
                result = session.run(query, parameters or {})
                records = [record.data() for record in result]
                return {
                    "status": "success",
                    "data": records,
                    "summary": result.consume().counters
                }
        except Exception as e:
            logger.error(f"Query execution failed: {e}")
            return {
                "status": "error",
                "error_message": str(e)
            }
    
    def execute_write(self, query: str, parameters: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        try:
            with self.driver.session(database=config.neo4j_database) as session:
                result = session.execute_write(lambda tx: tx.run(query, parameters or {}))
                return {
                    "status": "success",
                    "summary": result.consume().counters
                }
        except Exception as e:
            logger.error(f"Write query execution failed: {e}")
            return {
                "status": "error",
                "error_message": str(e)
            }
    
    def test_connection(self) -> bool:
        try:
            result = self.send_query("RETURN 'Neo4j is Ready!' as message")
            return result["status"] == "success"
        except Exception:
            return False

def tool_success(key: str, value: Any) -> Dict[str, Any]:
    return {
        "status": "success",
        key: value
    }

def tool_error(message: str) -> Dict[str, Any]:
    return {
        "status": "error",
        "error_message": message
    }

graphdb = GraphDB()