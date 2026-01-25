import os
import shutil
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_chroma import Chroma

load_dotenv()

# Configurações de Caminho
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# Adjusted to match existing folder name 'knowledge_base' instead of 'documentos_seguranca'
PDF_DIR = os.path.join(BASE_DIR, "knowledge_base") 
DB_DIR = os.path.join(BASE_DIR, "db")

def classify_chunk(text: str) -> str:
    """Classifica o chunk baseado em palavras-chave técnicas"""
    text = text.lower()
    if any(w in text for w in ['ec2', 'lambda', 'fargate', 'compute', 'cpu', 'instance', 'serverless']):
        return "Compute"
    if any(w in text for w in ['rds', 's3', 'efs', 'ebs', 'database', 'sql', 'storage', 'solr']):
        return "Storage_Data"
    if any(w in text for w in ['waf', 'shield', 'cloudfront', 'alb', 'firewall', 'gateway']):
        return "Edge_Security"
    if any(w in text for w in ['iam', 'permission', 'role', 'auth', 'cognito', 'kms']):
        return "Identity"
    return "General"

def reindex_knowledge_base():
    # 1. Configurar Embeddings para o M4 Pro (MPS)
    print("Iniciando Embeddings no Metal (MPS)...")
    # Note: If not on Mac Silicon, 'mps' might fail or just default to cpu depending on library version. 
    # But specifically requested for M4 Pro.
    try:
        embeddings = HuggingFaceEmbeddings(
            model_name="all-MiniLM-L6-v2",
            model_kwargs={'device': 'mps'}
        )
    except Exception as e:
        print(f"Failed to use MPS, falling back to CPU: {e}")
        embeddings = HuggingFaceEmbeddings(
            model_name="all-MiniLM-L6-v2"
        )

    # 2. Carregar e Processar PDFs + Markdown/Text
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    all_docs = []

    if not os.path.exists(PDF_DIR):
        print(f"Directory not found: {PDF_DIR}")
        return

    for file in os.listdir(PDF_DIR):
        file_path = os.path.join(PDF_DIR, file)
        
        docs_from_file = []
        if file.endswith(".pdf"):
            print(f"Processando: {file}...")
            try:
                loader = PyPDFLoader(file_path)
                docs_from_file = loader.load()
            except Exception as e:
                print(f"Error loading PDF {file}: {e}")

        elif file.endswith(".md") or file.endswith(".txt"):
             print(f"Processando: {file}...")
             try:
                 with open(file_path, 'r', encoding='utf-8') as f:
                     from langchain.schema import Document
                     docs_from_file = [Document(page_content=f.read(), metadata={"source": file})]
             except Exception as e:
                 print(f"Error loading text file {file}: {e}")
        
        if docs_from_file:
            chunks = text_splitter.split_documents(docs_from_file)
            for chunk in chunks:
                # Adiciona a categoria aos metadados do chunk
                chunk.metadata["category"] = classify_chunk(chunk.page_content)
                chunk.metadata["source"] = file
                all_docs.append(chunk)

    # 3. Criar/Atualizar o Banco Vetorial
    if os.path.exists(DB_DIR):
        print("Clearing existing DB...")
        shutil.rmtree(DB_DIR)

    print(f"Indexando {len(all_docs)} chunks no ChromaDB...")
    vector_db = Chroma.from_documents(
        documents=all_docs,
        embedding=embeddings,
        persist_directory=DB_DIR
    )
    print("✅ Base de conhecimento atualizada com sucesso!")

if __name__ == "__main__":
    reindex_knowledge_base()
