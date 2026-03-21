__import__('pysqlite3')                                                                     # Override system SQLite with newer version required by ChromaDB
import sys
sys.modules['sqlite3'] = sys.modules.pop('pysqlite3')
import os                                                                                   # Configuration: get .env
from dotenv import load_dotenv                                                              # Configuration: implement .env
import streamlit as st                                                                      # Streamlit front end
from rag import load_vector_store, retrieve_context, generate_response                      # rag.py code used in app

# Configuration: Roles, Greeting message
ASSISTANT = "assistant"
USER = "user"
GREETING = '''
"Hi! I am an HR assistant specializing in Singapore employment law and 
manpower regulations, and I'm here to help you make informed decisions for 
managing your workforce. My answers are grounded in facts sourced from 
Singapore government publications and related references, and are provided strictly on that basis. If you have any questions, ask away!"
'''

load_dotenv()

# Print the resolved path so you can see exactly where ChromaDB is looking
chroma_path = os.getenv("CHROMA_DB_PATH")
print(f"ChromaDB path from .env: {chroma_path}")
print(f"Resolved absolute path: {os.path.abspath(chroma_path)}")

# Chat title
st.title("HR Assistant")

# Initialize chat history, processing states, pending prompt 
if "chat_history" not in st.session_state:
    st.session_state.chat_history = [{ "role": ASSISTANT, "content": GREETING}]
if "processing" not in st.session_state:
    st.session_state.processing = False
if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = ""

# Display chat messages
for message in st.session_state.chat_history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

    # Check for user input
    if len(st.session_state.chat_history) < 1:
        in_msg = "Say something"
    else:
        in_msg = "Reply..."
        # print(len(st.session_state.chat_history))

# Handle pending prompt for RAG if user inputs a message
if prompt := st.chat_input(in_msg, disabled = st.session_state.processing):
    # Enter and save user message
    role = USER
    with st.chat_message(role):
        st.markdown(prompt)
    message = {"role": role, "content": prompt}
    st.session_state.chat_history.append(message)
    
    # Save pending prompt, pause and wait for RAG
    st.session_state.pending_prompt = prompt
    st.session_state.processing = True
    st.rerun()

# Handle RAG if processing state is True
if st.session_state.processing:
    # Spinner: indicate thinking/running
    with st.spinner("Thinking..."):
        # RAG: load vector store, get prompt, retrieve context, generate response
        db = load_vector_store()
        prompt = st.session_state.pending_prompt
        context = retrieve_context(prompt, db)
        response = generate_response(prompt, context)
    
    # Output the response, update chat history
    role = ASSISTANT
    with st.chat_message(role):
        st.markdown(response)
    message = {"role": role, "content": response}
    st.session_state.chat_history.append(message)

    # update processing state to enable input
    st.session_state.processing = False
    st.rerun()

    
