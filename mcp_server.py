
import os
import sqlite3
from typing import List, Dict, Any
from mcp_sdk.server import MCPServer, Tool, ToolParameter, ToolParameterType

# Configuration
SAFE_FILESYSTEM_ROOT = os.getenv("SAFE_FILESYSTEM_ROOT", "./mcp_data")
SQLITE_DB_PATH = os.getenv("SQLITE_DB_PATH", "./mcp_data/local.db")

class FilesystemTools:
    """A collection of tools for safe filesystem operations."""

    def __init__(self, root_dir: str):
        self.root_dir = os.path.abspath(root_dir)
        os.makedirs(self.root_dir, exist_ok=True)
        print(f"FilesystemTools initialized with root: {self.root_dir}")

    def _get_safe_path(self, relative_path: str) -> str:
        """Ensures the path is within the safe root directory."""
        full_path = os.path.abspath(os.path.join(self.root_dir, relative_path))
        if not full_path.startswith(self.root_dir):
            raise ValueError("Attempted to access path outside of safe root directory.")
        return full_path

    def read_file(self, path: str) -> str:
        """Reads the content of a file from the safe filesystem root."""
        safe_path = self._get_safe_path(path)
        if not os.path.exists(safe_path) or not os.path.isfile(safe_path):
            raise FileNotFoundError(f"File not found or is not a file: {path}")
        with open(safe_path, "r") as f:
            return f.read()

    def write_file(self, path: str, content: str) -> str:
        """Writes content to a file within the safe filesystem root."""
        safe_path = self._get_safe_path(path)
        os.makedirs(os.path.dirname(safe_path), exist_ok=True)
        with open(safe_path, "w") as f:
            f.write(content)
        return f"File \'{path}\' written successfully."

    def list_directory(self, path: str = ".") -> List[str]:
        """Lists the contents of a directory within the safe filesystem root."""
        safe_path = self._get_safe_path(path)
        if not os.path.exists(safe_path) or not os.path.isdir(safe_path):
            raise NotADirectoryError(f"Directory not found or is not a directory: {path}")
        return os.listdir(safe_path)

class SQLiteDataReader:
    """A collection of tools for reading data from a local SQLite database."""

    def __init__(self, db_path: str):
        self.db_path = os.path.abspath(db_path)
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        # Initialize a dummy database if it doesn't exist for demonstration
        if not os.path.exists(self.db_path):
            self._init_dummy_db()
        print(f"SQLiteDataReader initialized with DB: {self.db_path}")

    def _init_dummy_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, email TEXT)")
        cursor.execute("INSERT INTO users (name, email) VALUES (?, ?)", ("Alice", "alice@example.com"))
        cursor.execute("INSERT INTO users (name, email) VALUES (?, ?)", ("Bob", "bob@example.com"))
        conn.commit()
        conn.close()
        print(f"Dummy SQLite database created at {self.db_path}")

    def execute_read_query(self, query: str) -> List[Dict[str, Any]]:
        """Executes a read-only SQL query against the SQLite database and returns results."""
        if not query.lower().strip().startswith("select"):
            raise ValueError("Only SELECT queries are allowed for security reasons.")

        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row # Return rows as dictionary-like objects
        cursor = conn.cursor()
        try:
            cursor.execute(query)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        except sqlite3.Error as e:
            raise RuntimeError(f"SQLite query failed: {e}")
        finally:
            conn.close()

def main():
    print("Starting MCP Server...")

    filesystem_tools = FilesystemTools(SAFE_FILESYSTEM_ROOT)
    sqlite_reader = SQLiteDataReader(SQLITE_DB_PATH)

    tools = [
        Tool(
            name="read_file",
            description="Reads the content of a specified file.",
            parameters=[
                ToolParameter(name="path", type=ToolParameterType.STRING, description="The path to the file relative to the safe root.")
            ],
            function=filesystem_tools.read_file,
        ),
        Tool(
            name="write_file",
            description="Writes content to a specified file.",
            parameters=[
                ToolParameter(name="path", type=ToolParameterType.STRING, description="The path to the file relative to the safe root."),
                ToolParameter(name="content", type=ToolParameterType.STRING, description="The content to write to the file.")
            ],
            function=filesystem_tools.write_file,
        ),
        Tool(
            name="list_directory",
            description="Lists the contents of a specified directory.",
            parameters=[
                ToolParameter(name="path", type=ToolParameterType.STRING, description="The path to the directory relative to the safe root.", optional=True)
            ],
            function=filesystem_tools.list_directory,
        ),
        Tool(
            name="execute_read_query",
            description="Executes a read-only SQL query against the local SQLite database.",
            parameters=[
                ToolParameter(name="query", type=ToolParameterType.STRING, description="The SQL SELECT query to execute.")
            ],
            function=sqlite_reader.execute_read_query,
        ),
    ]

    server = MCPServer(tools=tools)
    server.start()

if __name__ == "__main__":
    main()
