
#!/bin/bash

# Start Docker services in detached mode
docker compose up -d

echo "Waiting for services to be ready..."

# Wait for Qdrant to be ready
until curl -s http://localhost:6333/collections > /dev/null; do
  echo "Waiting for Qdrant..."
  sleep 5
done
echo "Qdrant is ready!"

# Wait for Neo4j to be ready
until curl -s http://localhost:7474 > /dev/null; do
  echo "Waiting for Neo4j..."
  sleep 5
done
echo "Neo4j is ready!"

# Wait for Langfuse to be ready
until curl -s http://localhost:3000 > /dev/null; do
  echo "Waiting for Langfuse..."
  sleep 5
done
echo "Langfuse is ready!"

# Wait for Ollama to be ready
until curl -s http://localhost:11434/api/tags > /dev/null; do
  echo "Waiting for Ollama..."
  sleep 5
done
echo "Ollama is ready!"

# Pull the Llama3.1 model for Ollama
ollama pull llama3.1

# Run database initialization script
python3 db_init.py

# Start MCP server in background
python3 mcp_server.py &

# Keep the container running
tail -f /dev/null
