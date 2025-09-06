import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

class Config:
    def __init__(self):
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.neo4j_uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
        self.neo4j_username = os.getenv("NEO4J_USERNAME", "neo4j")
        self.neo4j_password = os.getenv("NEO4J_PASSWORD", "password")
        self.neo4j_database = os.getenv("NEO4J_DATABASE", "neo4j")
        self.model_name = os.getenv("MODEL_NAME", "openai/gpt-4o")
        self.data_directory = Path(os.getenv("DATA_DIRECTORY", "./data"))
        self.import_directory = Path(os.getenv("IMPORT_DIRECTORY", "./data"))
        self.max_file_lines = int(os.getenv("MAX_FILE_LINES", "100"))
        self.chunk_size = int(os.getenv("CHUNK_SIZE", "1000"))
        self.chunk_overlap = int(os.getenv("CHUNK_OVERLAP", "200"))
        
    def validate(self) -> bool:
        if not self.openai_api_key:
            raise ValueError("OPENAI_API_KEY environment variable is required")
        if not self.neo4j_password:
            raise ValueError("NEO4J_PASSWORD environment variable is required")
        return True
    
    def get_neo4j_import_dir(self) -> str:
        return str(self.import_directory.absolute())
    
    def ensure_directories(self):
        self.data_directory.mkdir(exist_ok=True)
        self.import_directory.mkdir(exist_ok=True)
        (self.data_directory / "product_reviews").mkdir(exist_ok=True)

config = Config()