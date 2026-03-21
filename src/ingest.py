__import__('pysqlite3')                                                                     # Override system SQLite with newer version required by ChromaDB
import sys
sys.modules['sqlite3'] = sys.modules.pop('pysqlite3')
import os                                                                                   # Configuration: get .env
from dotenv import load_dotenv                                                              # Configuration: implement .env
# from datasets import load_dataset                                                             # HuggingFace datasets
from langchain_core.documents import Document                                               # LangChain's document format
from langchain_community.document_loaders import DirectoryLoader, BSHTMLLoader, PyPDFLoader # BSHTMLLoader for wiki html, PyPDFLoader for Employment Act PDF
from langchain_text_splitters import RecursiveCharacterTextSplitter                         # Recursive chunking (paragraph, sentence, word, character, etc)
from langchain_ollama import OllamaEmbeddings                                               # Embedding (model must be same when querying)
from langchain_chroma import Chroma                                                         # Vector database (both raw and embedded)

# Configuration: data and vector database paths, chunk size and overlap
load_dotenv()

DATA_PATH = os.getenv("DATA_PATH", "src/data")              
CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", "chroma_db")
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", 500))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", 50))
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "mistral")

#Functions
def load_documents() -> list[Document]:
    '''
    Description: loads and converts source files from DATA_PATH into LangChain Document objects.
    Input: None (reads from DATA_PATH defined in .env)
    Output: list[Document] - list of LangChain documents
    '''
    # Load documents with their respective loaders
    html_loader = DirectoryLoader(DATA_PATH, glob="**/*.html", loader_cls=BSHTMLLoader) # HTML
    pdf_loader = DirectoryLoader(DATA_PATH, glob="**/*.pdf", loader_cls=PyPDFLoader) # PDF
    
    # Combine both lists and return
    documents = html_loader.load() + pdf_loader.load()
    print(f"Loaded {len(documents)} documents(s) from {DATA_PATH}")
    return documents


def split_documents(documents: list[Document]) -> list[Document]:
    '''
    Description: splits each Document's text into smaller overlapping chunks.
                    Preprocessing step before embedding text into vector space.
    Input: list[Document] - full-length Documents from load_documents()
    Ouptut: list[Document] - chunked Documnets, ready for embedding
    '''
    # Configure splitter: chunk size and amount of overlap based on .env (500, 50)
    splitter = RecursiveCharacterTextSplitter(
        chunk_size = CHUNK_SIZE,
        chunk_overlap = CHUNK_OVERLAP
    )
    # Split the documents and return
    chunks = splitter.split_documents(documents)
    print(f"Split into {len(chunks)} chunks")
    return chunks

def store_embeddings(chunks: list[Document]) -> Chroma:
    '''
    Description: Embeds each chunk into vector space and stores in ChromaDB.
    Input: list[Document] - chunked Documents from split_documents()
    Output: Chroma - vector store persistent (Disk) instance
    '''
    # Model configuration based on .env (mistral)
    embeddings = OllamaEmbeddings(model=OLLAMA_MODEL)

    # Create ChromaDB vector store from chunks
    embeddings = OllamaEmbeddings(model = OLLAMA_MODEL)
    db = Chroma.from_documents(
        documents = chunks,
        embedding = embeddings,
        persist_directory = CHROMA_DB_PATH
    )
    print(f"Stored {db._collection.count()} chunks in ChromaDB at {CHROMA_DB_PATH}")
    return db

# Main (for testing)
if __name__ == "__main__":
    documents = load_documents()
    chunks = split_documents(documents)
    store_embeddings(chunks)