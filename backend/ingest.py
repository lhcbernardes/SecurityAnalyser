import os
from dotenv import load_dotenv

load_dotenv()

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_chroma import Chroma

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
KB_DIR = os.path.join(BASE_DIR, "knowledge_base")
DB_DIR = os.path.join(BASE_DIR, "db")

def ingest_documents():
    if not os.path.exists(KB_DIR):
        print(f"Error: Knowledge Base directory not found at {KB_DIR}")
        return

    documents = []
    
    # Iterate over all files in the KB directory
    print(f"Scanning {KB_DIR} for documents...")
    for filename in os.listdir(KB_DIR):
        file_path = os.path.join(KB_DIR, filename)
        
        if filename.endswith(".md") or filename.endswith(".txt"):
            print(f"Loading {filename}...")
            # For markdown, we can just treat it as text
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    text = f.read()
                    # We create a Document object manually if not using a specific loader
                    # or use LangChain's TextLoader/UnstructuredMarkdownLoader
                    from langchain.schema import Document
                    doc = Document(page_content=text, metadata={"source": filename})
                    documents.append(doc)
            except Exception as e:
                print(f"Failed to load {filename}: {e}")
        
        elif filename.endswith(".pdf"):
             print(f"Loading PDF {filename}...")
             try:
                 loader = PyPDFLoader(file_path)
                 documents.extend(loader.load())
             except Exception as e:
                 print(f"Failed to load PDF {filename}: {e}")

    if not documents:
        print("No documents found to ingest.")
        return

    print(f"Loaded {len(documents)} source documents.")

    print("Splitting text...")
    # Improved chunking for RAG
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000, 
        chunk_overlap=200,
        separators=["\n\n", "\n", " ", ""]
    )
    chunks = text_splitter.split_documents(documents)
    print(f"Created {len(chunks)} text chunks.")

    print("Creating Vector Store (using Local HuggingFace Embeddings)...")
    # Using 'all-MiniLM-L6-v2' which is small and fast suitable for local use
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    # We create a persistent Chroma vector store. 
    # Note: If we want to fully reset the DB, we might want to delete the directory first
    # but Chroma handle updates reasonably well. For a clean slate:
    import shutil
    if os.path.exists(DB_DIR):
        print("\nClearing existing database for fresh ingestion...")
        shutil.rmtree(DB_DIR)
        
    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=DB_DIR
    )
    print(f"Vector store successfully created at {DB_DIR}")

if __name__ == "__main__":
    ingest_documents()
