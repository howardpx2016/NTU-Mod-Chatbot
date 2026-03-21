__import__('pysqlite3')                                                                     # Override system SQLite with newer version required by ChromaDB
import sys
sys.modules['sqlite3'] = sys.modules.pop('pysqlite3')
import os                                                                                   # Configuration: get .env
from dotenv import load_dotenv                                                              # Configuration: implement .env
from langchain_ollama import OllamaEmbeddings, OllamaLLM                                    # Embedding and LLM (model must be same when querying)
from langchain_chroma import Chroma                                                         # Vector database (both raw and embedded)
from langchain_core.prompts import PromptTemplate                                           # Template for prompt augmentation

# Configuration: data and vector database paths, embedding model
load_dotenv()            
CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", "chroma_db")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "mistral")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
TOP_K_RESULTS = int(os.getenv("TOP_K_RESULTS", 3))

# Functions: load vector store, retrieve context, generate response
def load_vector_store() -> Chroma:
    '''
    Description: connect to the vector store
    Input: None - file path already configured above (.env)
    Output: Chroma - the vector store
    '''
    # initialize embedding model based on .env (mistral) 
    embeddings = OllamaEmbeddings(model=OLLAMA_MODEL, base_url=OLLAMA_BASE_URL)

    # load and return Chroma store
    db = Chroma(persist_directory=CHROMA_DB_PATH, embedding_function=embeddings)
    return db

def retrieve_context(query: str, db: Chroma) -> str:
    '''
    Description: embed query, perform similarity search, return top-k text chunks
    Input: query, db
    Output: str - full context string, each chunk separated by double line break
    '''
    # embed query (implicit, same model) and perform similarity search, retrieving top-k results
    results = db.similarity_search(query, k=TOP_K_RESULTS)   # return type: list[Document]
    
    # return the top-k result as a single context string, with each result separated by a double line break
    context = "\n\n".join([doc.page_content for doc in results])
    return context

def generate_response(query: str, context: str) -> str:
    '''
    Description: build augmented prompt, initialize LLM, generate and return response
    Input: query, context
    Output: str - LLM-generated response
    '''
    # build augmented prompt
    prompt = PromptTemplate.from_template('''
        You are a helpful assistant for Singapore SME employers (think HR, Singapore MAS representative, etc). 
        Answer only using the provided context.
        If provided context does not contain exact knowledge or value, do the following:
            - explicitly state you don't have the exact information
            - offer an estimate/approximation/inference. explicitly state it is an estimate, 
                using words related to "estimate", "approximately", etc.                                              
        If the answer is not in the context, say you don't know.
                                            
        Context:
        {context}

        Question:
        {question}
    ''')
    prompt = prompt.format(context = context, question = query)

    # initialize LLM
    llm = OllamaLLM(model=OLLAMA_MODEL, base_url=OLLAMA_BASE_URL)

    # generate and reutrn response
    llm_response = llm.invoke(prompt)
    return llm_response

# Main (testing)
if __name__ == "__main__":
    db = load_vector_store()
    print(f"Chroma collection count: {db._collection.count()}\n")
    query = "How much CPF must I contribute as an employer?"
    print(f"query: {query}\n")
    context = retrieve_context(query, db)
    print(f"context: {context}\n")
    response = generate_response(query, context)
    print(f"response: {response}")