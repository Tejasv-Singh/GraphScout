import streamlit as st
import requests
from streamlit_agraph import agraph, Node, Edge, Config

API_URL = "http://localhost:8000"

st.set_page_config(page_title="GraphScout", layout="wide")
st.title("GraphScout: Hybrid GraphRAG Agent")

# Sidebar for Ingestion
with st.sidebar:
    st.header("Ingest Content")
    text_input = st.text_area("Paste text here", height=200)
    if st.button("Ingest"):
        if text_input:
            with st.spinner("Ingesting..."):
                try:
                    response = requests.post(f"{API_URL}/ingest", json={"text": text_input})
                    if response.status_code == 200:
                        st.success("Ingestion successful!")
                        st.json(response.json())
                    else:
                        st.error(f"Error: {response.text}")
                except Exception as e:
                    st.error(f"Connection failed: {e}")
        else:
            st.warning("Please enter text to ingest.")

# Main Area for Querying
st.header("Ask a Question")
query = st.text_input("Enter your query")

if st.button("Search"):
    if query:
        with st.spinner("Searching..."):
            try:
                response = requests.post(f"{API_URL}/query", json={"query": query})
                if response.status_code == 200:
                    data = response.json()
                    
                    col1, col2 = st.columns([1, 1])
                    
                    with col1:
                        st.subheader("Answer")
                        st.write(data["answer"])
                        
                        st.subheader("Vector Context")
                        for i, doc in enumerate(data["context"]["vector"]):
                            st.text_area(f"Chunk {i+1}", doc, height=100)

                    with col2:
                        st.subheader("Knowledge Graph Context")
                        graph_context = data["context"]["graph"]
                        
                        # Parse graph strings "Subject -> Predicate -> Object"
                        nodes = set()
                        edges = []
                        
                        if graph_context:
                            for item in graph_context:
                                try:
                                    parts = item.split(" -> ")
                                    if len(parts) == 3:
                                        subj, pred, obj = parts
                                        nodes.add(subj)
                                        nodes.add(obj)
                                        edges.append(Edge(source=subj, label=pred, target=obj))
                                except:
                                    continue
                            
                            agraph_nodes = [Node(id=n, label=n, size=20) for n in nodes]
                            config = Config(width=500, height=500, directed=True, nodeHighlightBehavior=True, highlightColor="#F7A7A6", collapsible=False)
                            
                            st.write(f"Found {len(nodes)} entities and {len(edges)} relationships.")
                            return_value = agraph(nodes=agraph_nodes, edges=edges, config=config)
                        else:
                            st.info("No network graph context found.")

                else:
                    st.error(f"Error: {response.text}")
            except Exception as e:
                st.error(f"Connection failed: {e}")
    else:
        st.warning("Please enter a query.")
