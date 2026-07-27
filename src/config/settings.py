import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    COHERE_API_KEY: str = os.getenv("COHERE_API_KEY", "")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "command-r-plus")
    EMBEDDINGS_MODEL: str = os.getenv("EMBEDDINGS_MODEL", "embed-english-v3.0")

    VECTOR_STORE_PATH: str = os.getenv("VECTOR_STORE_PATH", "./data/vector_store")
    DOCUMENTS_PATH: str = os.getenv("DOCUMENTS_PATH", "./documents")

    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    DEBUG: bool = os.getenv("DEBUG", "true").lower() == "true"

settings = Settings()
