
# Universal Multi-Agent Knowledge Engine

This repository contains a production-ready, self-contained, and containerized "Universal Multi-Agent Knowledge Engine" built entirely using free, open-source tools. It integrates various AI and data management components to create a robust multi-agent system.

## Architecture and Components

The system is designed with the following key components:

1.  **Orchestration Layer**: LangGraph (Python) for managing state, routing, and agent handoffs.
2.  **Local LLM Engine**: Ollama API wrappers, configured for local weights like Llama-3.1-8B.
3.  **Hybrid RAG**: Qdrant (Vector search) for semantic retrieval and Neo4j Community Edition (Knowledge Graph) for structured knowledge via Cypher queries.
4.  **Tooling Interface**: Model Context Protocol (MCP) using a custom Python SDK to create a secure local tool gateway.
5.  **Observability & Auditing**: Langfuse integration for structured open-telemetry logging and execution tracing.
6.  **Guardrails**: NeMo Guardrails configuration files for structural input/output verification.
7.  **Evaluation Framework**: RAGAS python tests to measure correctness, faithfulness, and context recall.

## Getting Started

These instructions will get you a copy of the project up and running on your local machine for development and testing purposes.

### Prerequisites

Before you begin, ensure you have the following installed:

*   Docker and Docker Compose (Docker Desktop is recommended for ease of use).
*   Python 3.9+ (for local development and running scripts outside Docker, though most components run within containers).

### Setup and Installation

1.  **Clone the repository:**

    ```bash
    git clone https://github.com/your-username/universal-multi-agent-knowledge-engine.git
    cd universal-multi-agent-knowledge-engine
    ```

2.  **Environment Variables:**

    Create a `.env` file by copying `.env.example` and fill in the necessary details, especially for Langfuse. For local development, the default values should work for most services.

    ```bash
    cp .env.example .env
    # Open .env and update LANGFUSE_PUBLIC_KEY and LANGFUSE_SECRET_KEY if you plan to use Langfuse Cloud.
    ```

3.  **Build and Start Services:**

    Use Docker Compose to spin up all the required services (Qdrant, Neo4j, Langfuse, Ollama).

    ```bash
    docker compose up --build -d
    ```

    This command will:
    *   Build the application Docker image.
    *   Start Qdrant (vector database) on `http://localhost:6333`.
    *   Start Neo4j (graph database) on `http://localhost:7474` (browser) and `bolt://localhost:7687` (bolt).
    *   Start Langfuse (observability platform) on `http://localhost:3000`.
    *   Start Ollama (local LLM server) on `http://localhost:11434`.
    *   Pull the `llama3.1` model into Ollama.
    *   Run `db_init.py` to initialize Qdrant collections and Neo4j schema.
    *   Start the `mcp_server.py` in the background.

4.  **Verify Services (Optional):**

    You can check the status of your Docker containers:

    ```bash
    docker compose ps
    ```

    Access the UIs:
    *   Qdrant: `http://localhost:6333/dashboard`
    *   Neo4j Browser: `http://localhost:7474` (User: `neo4j`, Password: `password`)
    *   Langfuse UI: `http://localhost:3000`
    *   Ollama API: `http://localhost:11434`

## Usage

Once all services are up and running, you can interact with the LangGraph agent system.

### Running the LangGraph Workflow

The `graph.py` script demonstrates how to invoke the multi-agent workflow. You can run it from within the Docker container or locally if you have all Python dependencies installed and configured to connect to the Dockerized services.

To run an example query:

```bash
python3 graph.py
```

This will execute the example queries defined in `graph.py` and print the generated responses.

### Interacting with the MCP Server

The `mcp_server.py` exposes a secure tool gateway. Agents within the LangGraph can call these tools. For example, to test the `read_file` tool (conceptual call):

```python
# This is a conceptual example of how an agent would use the tool
# The actual call happens within the execution_agent in graph.py
# You can manually test the MCP server if needed (e.g., via curl or a Python client)
# curl -X POST http://localhost:8000/execute/read_file -H "Content-Type: application/json" -d '{"path": "test.txt"}'
```

## Evaluation

The `test_eval.py` script uses the RAGAS framework to evaluate the performance of the RAG pipeline. This script uses dummy data and dummy LLM/embedding implementations for demonstration purposes. In a real scenario, you would integrate your actual RAG components.

To run the evaluation:

```bash
python3 test_eval.py
```

This will output the RAGAS metrics (faithfulness, answer relevancy, context recall) based on the dummy dataset.

## Project Structure

```
universal-multi-agent-knowledge-engine/
├── docker-compose.yml         # Defines and runs the multi-container Docker application
├── Dockerfile                 # Dockerfile for the main application container
├── entrypoint.sh              # Entrypoint script for the Docker container
├── requirements.txt           # Python dependencies
├── .env.example               # Example environment variables
├── db_init.py                 # Script to initialize Qdrant and Neo4j
├── mcp_server.py              # Model Context Protocol (MCP) server implementation
├── graph.py                   # LangGraph orchestration workflow
├── guardrails_rails_config/   # NeMo Guardrails configuration files
│   ├── config.yaml
│   └── rails.co
├── test_eval.py               # RAGAS evaluation framework tests
└── README.md                  # Project README (this file)
```

## Contributing

Contributions are welcome! Please feel free to open issues or submit pull requests.

## License

This project is open-source and available under the MIT License.
