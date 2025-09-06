from google.adk.models.lite_llm import LiteLlm
from typing import Dict, Any, List, Optional
import logging
from ..config import config

logger = logging.getLogger(__name__)

class LLMClient:
    def __init__(self, model_name: Optional[str] = None):
        self.model_name = model_name or config.model_name
        self.client = LiteLlm(model=self.model_name)
        
    def completion(self, messages: List[Dict[str, str]], tools: Optional[List[Dict]] = None, **kwargs) -> Dict[str, Any]:
        try:
            return self.client.llm_client.completion(
                model=self.model_name,
                messages=messages,
                tools=tools or [],
                **kwargs
            )
        except Exception as e:
            logger.error(f"LLM completion error: {e}")
            raise
    
    def test_connection(self) -> bool:
        try:
            response = self.completion(
                messages=[{"role": "user", "content": "Are you ready?"}]
            )
            return True
        except Exception as e:
            logger.error(f"LLM connection test failed: {e}")
            return False
    
    @property
    def llm_client(self):
        return self.client

llm_client = LLMClient()