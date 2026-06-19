
import os
from qdrant_client import QdrantClient, models
from neo4j import GraphDatabase

# Configuration from environment variables or defaults
QDRANT_HOST = os.getenv("QDRANT_HOST", "localhost")
QDRANT_PORT = int(os.getenv("QDRANT_PORT", 6333))
NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password")
OLLAMA_API_BASE_URL = os.getenv("OLLAMA_API_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1") # Assuming llama3.1 is available in Ollama

# Qdrant Client Initialization
def init_qdrant_client():
    client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)
    print(f"Connected to Qdrant at {QDRANT_HOST}:{QDRANT_PORT}")
    return client

def create_qdrant_collection(client: QdrantClient, collection_name: str, vector_size: int = 768):
    try:
        client.recreate_collection(
            collection_name=collection_name,
            vectors_config=models.VectorParams(size=vector_size, distance=models.Distance.COSINE),
        )
        print(f"Collection '{collection_name}' created or recreated in Qdrant.")
    except Exception as e:
        print(f"Error creating Qdrant collection: {e}")

# Neo4j Driver Initialization
def init_neo4j_driver():
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    driver.verify_connectivity()
    print(f"Connected to Neo4j at {NEO4J_URI}")
    return driver

def create_neo4j_schema(driver):
    with driver.session() as session:
        # Example: Create a unique constraint for Node labels
        session.run("CREATE CONSTRAINT IF NOT EXISTS FOR (n:Document) REQUIRE n.id IS UNIQUE")
        session.run("CREATE CONSTRAINT IF NOT EXISTS FOR (n:Concept) REQUIRE n.name IS UNIQUE")
        session.run("CREATE CONSTRAINT IF NOT EXISTS FOR (n:Entity) REQUIRE n.name IS UNIQUE")
        print("Neo4j schema constraints created.")

# Embedding Generation (using Ollama)
# This is a placeholder for actual embedding generation logic.
# In a real scenario, you would use an Ollama client to get embeddings.
# For now, we'll just define a function that would use it.
class OllamaEmbeddings:
    def __init__(self, api_base_url: str, model: str):
        self.api_base_url = api_base_url
        self.model = model
        print(f"Ollama Embeddings configured for {model} at {api_base_url}")

    def get_embedding(self, text: str):
        # In a real implementation, this would call the Ollama API
        # For demonstration, returning a dummy vector
        print(f"Generating dummy embedding for: {text[:30]}...")
        return [0.1] * 768 # Assuming a vector size of 768


if __name__ == "__main__":
    print("Initializing database layers...")

    # Initialize Qdrant
    qdrant_client = init_qdrant_client()
    create_qdrant_collection(qdrant_client, "knowledge_base")
    qdrant_client.close()

    # Initialize Neo4j
    neo4j_driver = init_neo4j_driver()
    create_neo4j_schema(neo4j_driver)
    neo4j_driver.close()

    # Initialize Ollama Embeddings (conceptual for now)
    ollama_embeddings = OllamaEmbeddings(OLLAMA_API_BASE_URL, OLLAMA_MODEL)
    # Example usage (will be integrated into RAG later)
    dummy_embedding = ollama_embeddings.get_embedding("This is a test sentence.")
    print(f"Dummy embedding generated: {dummy_embedding[:5]}...")

    print("Database layers initialized successfully.")
