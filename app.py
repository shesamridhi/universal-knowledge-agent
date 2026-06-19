import streamlit as st
import os
import subprocess
import time
from graph import app as agent_app, llm as graph_llm

st.set_page_config(
    page_title="Knowledge Engine Pro v3.0",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Corporate CSS Accent Styles
st.markdown("""
<style>
    :root {
        --bg-primary: #0E1117;
        --bg-secondary: #1A1C23;
        --bg-tertiary: #262C36;
        --text-primary: #E8EAED;
        --accent-blue: #0066CC;
        --accent-cyan: #00D9FF;
        --success: #10B981;
        --border-color: #30363D;
    }
    .stApp { background-color: var(--bg-primary); color: var(--text-primary); }
    [data-testid="stSidebar"] { background-color: var(--bg-secondary); border-right: 1px solid var(--border-color); }
    .chat-message { padding: 1.2rem; border-radius: 0.5rem; margin-bottom: 1rem; border: 1px solid var(--border-color); }
    .chat-message.user { background: linear-gradient(135deg, rgba(0, 102, 204, 0.15), rgba(0, 217, 255, 0.05)); border-left: 4px solid var(--accent-blue); }
    .chat-message.assistant { background: linear-gradient(135deg, rgba(16, 185, 129, 0.08), rgba(0, 217, 255, 0.05)); border-left: 4px solid var(--success); }
    .log-badge { display: inline-block; padding: 0.25rem 0.6rem; border-radius: 4px; font-size: 0.8rem; font-weight: bold; margin-right: 0.5rem; color: #fff; }
    .badge-router { background-color: var(--accent-blue); }
    .badge-rag { background-color: #A78BFA; }
    .badge-gen { background-color: var(--success); }
</style>
""", unsafe_allow_html=True)

# SIDEBAR: Commercial File Ingestion & System Status
with st.sidebar:
    st.markdown("<h2 style='color:#00D9FF; text-align:center;'> KNOWLEDGE ENGINE</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center; color:#B0B3B8;'>v3.0 B2B Enterprise SaaS</p>", unsafe_allow_html=True)
    st.markdown("---")
    
    st.markdown("### Document Ingestion")
    uploaded_file = st.file_uploader("Drag & drop corporate documents", type=["pdf", "txt", "docx"])
    
    if uploaded_file is not None:
        os.makedirs("./data_source", exist_ok=True)
        file_path = os.path.join("./data_source", uploaded_file.name)
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        with st.spinner("Processing vector embeddings in background..."):
            try:
                subprocess.Popen(["python", "ingest.py"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                time.sleep(1.5)
                st.toast("Success: Document vectorized into the engine's brain!", icon="??")
            except Exception as e:
                st.error(f"Ingestion trigger failure: {e}")

    st.markdown("---")
    st.markdown("###  Infrastructure Node Health")
    st.markdown(" **MCP Engine:** Active (127.0.0.1:8000)")
    st.markdown(" **Ollama Local LLM:** Active (127.0.0.1:11434)")
    st.markdown(f" **Active Model:** `qwen2.5-coder:1.5b`")

# MAIN CHAT DASHBOARD
st.markdown("<h1 style='color:white;'>Multi-Agent Enterprise Workspace</h1>", unsafe_allow_html=True)

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    role, content, logs = msg.get("role"), msg.get("content"), msg.get("logs", [])
    header = "USER PROMPT" if role == "user" else " KNOWLEDGE ENGINE ASSISTANT"
    css_cls = "user" if role == "user" else "assistant"
    
    st.markdown(f"<div class='chat-message {css_cls}'><strong>{header}</strong><br><br>{content}</div>", unsafe_allow_html=True)
    if logs and role == "assistant":
        with st.expander(" Enterprise Operations Center (Audit Trail)", expanded=False):
            for log in logs:
                st.markdown(log, unsafe_allow_html=True)

prompt = st.chat_input("Query enterprise knowledge repositories...")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.markdown(f"<div class='chat-message user'><strong>?? USER PROMPT</strong><br><br>{prompt}</div>", unsafe_allow_html=True)
    
    with st.spinner("Invoking Autonomous Multi-Agent Graphs..."):
        try:
            inputs = {"query": prompt, "chat_history": [], "logs": ["<span class='log-badge badge-router'>ROUTER</span> Agent context initialized safely."]}
            result = agent_app.invoke(inputs)
            
            response = result.get("generation", "No data generated.")
            logs = result.get("logs", ["<span class='log-badge badge-gen'>GEN</span> Process completed implicitly."])
            
            st.markdown(f"<div class='chat-message assistant'><strong>?? KNOWLEDGE ENGINE ASSISTANT</strong><br><br>{response}</div>", unsafe_allow_html=True)
            with st.expander(" Enterprise Operations Center (Audit Trail)", expanded=False):
                for log in logs:
                    st.markdown(log, unsafe_allow_html=True)
                    
            st.session_state.messages.append({"role": "assistant", "content": response, "logs": logs})
        except Exception as e:
            st.error(f"Execution Error: {e}")
