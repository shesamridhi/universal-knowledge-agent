
FROM python:3.12-slim-bookworm

WORKDIR /app

# Install system dependencies for Neo4j and build tools
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    git \
    openjdk-17-jdk \
    && rm -rf /var/lib/apt/lists/*

# Set JAVA_HOME for Neo4j driver
ENV JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
ENV PATH=$PATH:$JAVA_HOME/bin

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the dummy mcp_sdk for now
COPY mcp_sdk ./mcp_sdk

COPY . .

# Expose ports for MCP server and any other potential services
EXPOSE 8000

CMD ["/app/entrypoint.sh"]
