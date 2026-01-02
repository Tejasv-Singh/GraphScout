import streamlit as st
import requests
import json
from streamlit_agraph import agraph, Node, Edge, Config

API_URL = "http://localhost:8000"

# --- Page Config & Styling ---
st.set_page_config(page_title="GraphScout", layout="wide", page_icon="🕸️")

st.markdown("""
<style>
    /* Global Styles */
    .stApp {
        background-color: #0E1117;
        color: #FAFAFA;
    }
    
    /* Title Styling */
    h1 {
        font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
        font-weight: 700;
        color: #00FFAA; /* Neon Green Accent */
        text-align: center;
        padding-bottom: 20px;
        border-bottom: 2px solid #262730;
    }

    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background-color: #161B22;
        border-right: 1px solid #30363D;
    }

    /* Chat Message Styling */
    .stChatMessage {
        background-color: #161B22;
        border: 1px solid #30363D;
        border-radius: 10px;
        padding: 10px;
        margin-bottom: 10px;
    }

    /* Tab Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: transparent;
        border-radius: 4px 4px 0px 0px;
        color: #8B949E;
        font-weight: 600;
    }
    .stTabs [aria-selected="true"] {
        background-color: transparent;
        color: #00FFAA;
        border-bottom: 2px solid #00FFAA;
    }
</style>
""", unsafe_allow_html=True)

st.title("🕸️ GraphScout")
st.caption("Hybrid GraphRAG Agent | Powered by Neo4j & ChromaDB")

# --- Session State ---
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- Sidebar: Ingestion ---
with st.sidebar:
    st.header("📚 Knowledge Base")
    with st.expander("Ingest New Content", expanded=True):
        text_input = st.text_area("Paste article or text", height=150, placeholder="Paste text here...")
        if st.button("Ingest Content", type="primary"):
            if text_input:
                with st.spinner("Processing..."):
                    try:
                        response = requests.post(f"{API_URL}/ingest", json={"text": text_input})
                        if response.status_code == 200:
                            st.success("✅ Ingestion successful!")
                            st.json(response.json())
                        else:
                            st.error(f"❌ Error: {response.text}")
                    except Exception as e:
                        st.error(f"❌ Connection failed: {e}")
            else:
                st.warning("⚠️ input cannot be empty")
    
    st.markdown("---")
    st.markdown("### System Status")
    st.markdown("🟢 **Frontend**: Online")
    # We could check backend status here realistically

# --- Chat Interface ---

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        # If the message has extra data (like graph), render it
        if "data" in message:
            data = message["data"]
            tabs = st.tabs(["🕸️ Knowledge Graph", "📄 Source Context"])
            
            with tabs[0]:
                if "graph_data" in data and data["graph_data"]:
                    # Render Graph
                    nodes = data["graph_data"]["nodes"]
                    edges = data["graph_data"]["edges"]
                    
                    config = Config(
                        width=700, 
                        height=500, 
                        directed=True, 
                        nodeHighlightBehavior=True, 
                        highlightColor="#00FFAA", 
                        collapsible=False,
                        node={'labelProperty': 'label', 'renderLabel': True},
                        link={'labelProperty': 'label', 'renderLabel': True}
                    )
                    agraph(nodes=[Node(**n) for n in nodes], edges=[Edge(**e) for e in edges], config=config)
                else:
                    st.info("No graph context found for this query.")
            
            with tabs[1]:
                if "vector_context" in data:
                    for i, doc in enumerate(data["vector_context"]):
                        st.markdown(f"**Chunk {i+1}**")
                        st.code(doc, language="text")

# Chat Logic
if prompt := st.chat_input("Ask a question about your knowledge base..."):
    # 1. Add User Message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 2. Get Bot Response
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        with st.spinner("Thinking..."):
            try:
                response = requests.post(f"{API_URL}/query", json={"query": prompt})
                if response.status_code == 200:
                    data = response.json()
                    answer = data["answer"]
                    
                    # Prepare extra data for storing
                    graph_context = data["context"]["graph"]
                    vector_context = data["context"]["vector"]
                    
                    # Process Graph Data for Agraph
                    nodes_set = set()
                    edges_list = []
                    agraph_nodes = []
                    agraph_edges = []
                    
                    if graph_context:
                        for item in graph_context:
                            try:
                                parts = item.split(" -> ")
                                if len(parts) == 3:
                                    subj, pred, obj = parts
                                    if subj not in nodes_set:
                                        nodes_set.add(subj)
                                        agraph_nodes.append({"id": subj, "label": subj, "size": 25, "color": "#00FFAA"})
                                    if obj not in nodes_set:
                                        nodes_set.add(obj)
                                        agraph_nodes.append({"id": obj, "label": obj, "size": 20, "color": "#007AFF"})
                                    
                                    agraph_edges.append({"source": subj, "label": pred, "target": obj, "color": "#6E7681"})
                            except:
                                continue
                    
                    graph_data_dict = {"nodes": agraph_nodes, "edges": agraph_edges}

                    # Display Answer
                    message_placeholder.markdown(answer)
                    
                    # Render Tabs Immediately
                    tabs = st.tabs(["🕸️ Knowledge Graph", "📄 Source Context"])
                    with tabs[0]:
                        if agraph_nodes:
                            config = Config(
                                width=700, 
                                height=500, 
                                directed=True, 
                                nodeHighlightBehavior=True, 
                                highlightColor="#00FFAA", 
                                collapsible=False
                            )
                            # Convert dicts back to objects for rendering NOW
                            _nodes = [Node(id=n["id"], label=n["label"], size=n["size"], color=n.get("color")) for n in agraph_nodes]
                            _edges = [Edge(source=e["source"], label=e["label"], target=e["target"], color=e.get("color")) for e in agraph_edges]
                            agraph(nodes=_nodes, edges=_edges, config=config)
                        else:
                            st.info("No network graph context found.")
                    
                    with tabs[1]:
                        for i, doc in enumerate(vector_context):
                            st.markdown(f"**Chunk {i+1}**")
                            st.code(doc, language="text")

                    # Add Assistant Message to History
                    st.session_state.messages.append({
                        "role": "assistant", 
                        "content": answer,
                        "data": {
                            "graph_data": graph_data_dict,
                            "vector_context": vector_context
                        }
                    })

                else:
                    st.error(f"Error: {response.text}")
            except Exception as e:
                st.error(f"Connection failed: {e}")
