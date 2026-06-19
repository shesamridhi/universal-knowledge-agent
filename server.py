
import os
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import List, Dict, Any, Callable, Optional
from enum import Enum

class ToolParameterType(Enum):
    STRING = "string"
    INTEGER = "integer"
    BOOLEAN = "boolean"
    OBJECT = "object"
    ARRAY = "array"

class ToolParameter:
    def __init__(self, name: str, type: ToolParameterType, description: str, optional: bool = False):
        self.name = name
        self.type = type
        self.description = description
        self.optional = optional

    def to_dict(self):
        return {
            "name": self.name,
            "type": self.type.value,
            "description": self.description,
            "optional": self.optional
        }

class Tool:
    def __init__(self, name: str, description: str, parameters: List[ToolParameter], function: Callable):
        self.name = name
        self.description = description
        self.parameters = parameters
        self.function = function

    def to_dict(self):
        return {
            "name": self.name,
            "description": self.description,
            "parameters": [p.to_dict() for p in self.parameters]
        }

class MCPServer:
    def __init__(self, tools: List[Tool], host: str = "0.0.0.0", port: int = 8000):
        self.tools = {tool.name: tool for tool in tools}
        self.host = host
        self.port = port
        self._server = None

    def _handle_tools_discovery(self):
        return json.dumps([tool.to_dict() for tool in self.tools.values()]).encode("utf-8")

    def _handle_tool_execution(self, tool_name: str, args: Dict[str, Any]):
        if tool_name not in self.tools:
            return json.dumps({"error": f"Tool \'{tool_name}\' not found"}).encode("utf-8"), 404
        tool = self.tools[tool_name]
        try:
            result = tool.function(**args)
            return json.dumps({"result": result}).encode("utf-8"), 200
        except Exception as e:
            return json.dumps({"error": str(e)}).encode("utf-8"), 500

    def start(self):
        class Handler(BaseHTTPRequestHandler):
            def do_GET(handler_self):
                if handler_self.path == "/tools":
                    response = self._handle_tools_discovery()
                    handler_self.send_response(200)
                    handler_self.send_header("Content-type", "application/json")
                    handler_self.end_headers()
                    handler_self.wfile.write(response)
                else:
                    handler_self.send_response(404)
                    handler_self.end_headers()

            def do_POST(handler_self):
                if handler_self.path.startswith("/execute/"):
                    tool_name = handler_self.path.split("/")[2]
                    content_length = int(handler_self.headers["Content-Length"])
                    post_data = handler_self.rfile.read(content_length)
                    args = json.loads(post_data.decode("utf-8"))
                    response, status = self._handle_tool_execution(tool_name, args)
                    handler_self.send_response(status)
                    handler_self.send_header("Content-type", "application/json")
                    handler_self.end_headers()
                    handler_self.wfile.write(response)
                else:
                    handler_self.send_response(404)
                    handler_self.end_headers()

        self._server = HTTPServer((self.host, self.port), Handler)
        print(f"MCP Server starting on {self.host}:{self.port}")
        try:
            self._server.serve_forever()
        except KeyboardInterrupt:
            print("MCP Server stopping.")
            self._server.shutdown()

if __name__ == "__main__":
    # Example usage:
    def greet(name: str):
        return f"Hello, {name}!"

    example_tool = Tool(
        name="greet",
        description="Greets a person by name.",
        parameters=[
            ToolParameter(name="name", type=ToolParameterType.STRING, description="The name of the person to greet.")
        ],
        function=greet,
    )

    server = MCPServer(tools=[example_tool])
    server.start()
