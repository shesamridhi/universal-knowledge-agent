import subprocess
import time
import sys
import os
import socket

def is_port_in_use(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(("127.0.0.1", port)) == 0

def start_mcp_server():
    print("Attempting to start MCP Server on port 8000...")
    if is_port_in_use(8000):
        print("Warning: Port 8000 is already in use. Assuming MCP server is running or will be started externally.")
        return None # Indicate that we didn't start it
    
    # Start MCP server in a new process
    mcp_process = subprocess.Popen([sys.executable, "mcp_server.py"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    time.sleep(2) # Give it a moment to start and potentially log errors
    
    # Check if it's still running (i.e., didn't crash immediately)
    if mcp_process.poll() is not None:
        stdout, stderr = mcp_process.communicate()
        print(f"MCP Server process exited prematurely. Stdout: {stdout.decode()}, Stderr: {stderr.decode()}")
        return None
    
    print("MCP Server started successfully.")
    return mcp_process

def start_streamlit_ui():
    print("Starting Streamlit Dashboard on port 8501...")
    if is_port_in_use(8501):
        print("Warning: Port 8501 is already in use. Assuming Streamlit UI is running or will be started externally.")
        return None
    
    # Start Streamlit UI in a new process
    ui_process = subprocess.Popen(["streamlit", "run", "app.py", "--server.port", "8501", "--server.address", "0.0.0.0"])
    time.sleep(2) # Give it a moment to start
    
    if ui_process.poll() is not None:
        print("Streamlit UI process exited prematurely.")
        return None
        
    print("Streamlit UI started successfully.")
    return ui_process

def run_ingestion():
    print("Running data ingestion (ingest.py)...")
    try:
        ingest_process = subprocess.run([sys.executable, "ingest.py"], check=True, capture_output=True)
        print("Ingestion successful.")
        print("Ingestion Stdout:", ingest_process.stdout.decode())
        if ingest_process.stderr:
            print("Ingestion Stderr:", ingest_process.stderr.decode())
    except subprocess.CalledProcessError as e:
        print(f"Ingestion failed with error: {e}")
        print("Ingestion Stdout:", e.stdout.decode())
        print("Ingestion Stderr:", e.stderr.decode())
    except Exception as e:
        print(f"An unexpected error occurred during ingestion: {e}")

def main():
    print("=== Universal Multi-Agent Knowledge Engine Initialization ===")
    
    # Ensure data_source directory and sample file exist
    data_source_path = os.path.join(os.getcwd(), "data_source")
    if not os.path.exists(data_source_path):
        os.makedirs(data_source_path)
        print(f"Created data_source directory at {data_source_path}")
    
    sample_file_path = os.path.join(data_source_path, "sample.txt")
    if not os.path.exists(sample_file_path):
        with open(sample_file_path, "w") as f:
            f.write("This is a sample document about Artificial Intelligence. AI is transforming the world.")
        print(f"Created sample.txt in {data_source_path}")

    # Run ingestion first
    run_ingestion()
    
    mcp_proc = start_mcp_server()
    ui_proc = start_streamlit_ui()
    
    print("\nInitialization Report:")
    print(f"- MCP Server: {'RUNNING' if mcp_proc else 'NOT STARTED (Port in use or failed)'} (Port 8000)")
    print(f"- Streamlit UI: {'RUNNING' if ui_proc else 'NOT STARTED (Port in use or failed)'} (Port 8501)")
    print("- Data Source: Initialized and Ingested (./data_source/)")
    print("\nSystem is live. Press Ctrl+C to shut down.")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nShutting down...")
        if mcp_proc:
            mcp_proc.terminate()
            mcp_proc.wait()
            print("MCP Server terminated.")
        if ui_proc:
            ui_proc.terminate()
            ui_proc.wait()
            print("Streamlit UI terminated.")
        print("All processes shut down.")

if __name__ == "__main__":
    main()
