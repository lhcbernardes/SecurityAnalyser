from fastapi import FastAPI, File, UploadFile
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import os
from dotenv import load_dotenv

load_dotenv()

from detector import YOLODetector
from rag_engine import RAGEngine
from report_generator import generate_pdf_report
from pydantic import BaseModel
from typing import List, Dict, Optional

app = FastAPI()

# Allow CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Paths - Update these when you have the real model files
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(os.path.dirname(BASE_DIR), "model") # Assuming a model sibling folder
# Using placeholders or trying to find them dynamically could be added here
WEIGHTS_PATH = os.path.join(MODEL_DIR, "yolov3.weights") 
CONFIG_PATH = os.path.join(MODEL_DIR, "yolov3.cfg")
CLASSES_PATH = os.path.join(MODEL_DIR, "coco.names") # or obj.names from custom training

detector = YOLODetector(CONFIG_PATH, WEIGHTS_PATH, CLASSES_PATH)

# Initialize RAG Engine
try:
    rag_engine = RAGEngine()
    print("RAG Engine initialized successfully.")
except Exception as e:
    print(f"Warning: RAG Engine failed to initialize: {e}")
    rag_engine = None

class AnalysisResultModel(BaseModel):
    filename: str
    image_path: Optional[str] = None
    detections: List[Dict]
    flaws: List[str]
    stride_report: Dict[str, List[str]]
    mitre_report: Dict[str, List[str]]
    owasp_report: Dict[str, List[str]]
    rag_analysis: Optional[str] = None

@app.get("/")
def read_root():
    return {"message": "Security Analyser Backend is Running"}

@app.post("/analyze")
async def analyze_image(file: UploadFile = File(...)):
    contents = await file.read()
    
    # Save image temporarily for report generation
    temp_filename = f"temp_{file.filename}"
    temp_path = os.path.join(BASE_DIR, "temp", temp_filename)
    os.makedirs(os.path.dirname(temp_path), exist_ok=True)
    with open(temp_path, "wb") as f:
        f.write(contents)
    
    # 1. Detect objects
    detections = detector.detect(contents)
    
    # 2. Analyze logic flaws - DEPRECATED (Replaced by RAG)
    flaws = []
    
    # 3. STRIDE Analysis - DEPRECATED (Replaced by RAG)
    stride_report = {
        "Spoofing (Falsificação)": [],
        "Tampering (Violação)": [],
        "Repudiation (Repúdio)": [],
        "Information Disclosure (Divulgação de Informação)": [],
        "Denial of Service (Negação de Serviço)": [],
        "Elevation of Privilege (Elevação de Privilégio)": []
    }

    # 4. MITRE & OWASP Analysis - DEPRECATED (Replaced by RAG)
    mitre_report = {
        "Initial Access (Acesso Inicial)": [],
        "Execution (Execução)": [],
        "Persistence (Persistência)": [],
        "Privilege Escalation (Escalação de Privilégio)": [],
        "Defense Evasion (Evasão de Defesa)": [],
        "Credential Access (Acesso a Credenciais)": [],
        "Discovery (Descoberta)": [],
        "Lateral Movement (Movimentação Lateral)": [],
        "Collection (Coleta)": [],
        "Exfiltration (Exfiltração)": [],
        "Impact (Impacto)": []
    }
    
    owasp_report = {
        "A01:2021-Broken Access Control (Quebra de Controle de Acesso)": [],
        "A02:2021-Cryptographic Failures (Falhas Criptográficas)": [],
        "A03:2021-Injection (Injeção)": [],
        "A04:2021-Insecure Design (Design Inseguro)": [],
        "A05:2021-Security Misconfiguration (Configuração Insegura)": [],
        "A06:2021-Vulnerable and Outdated Components (Componentes Vulneráveis e Desatualizados)": [],
        "A07:2021-Identification and Authentication Failures (Falhas de Identificação e Autenticação)": [],
        "A08:2021-Software and Data Integrity Failures (Falhas de Integridade de Software e Dados)": [],
        "A09:2021-Security Logging and Monitoring Failures (Falhas de Log e Monitoramento de Segurança)": [],
        "A10:2021-Server-Side Request Forgery (SSRF)": []
    }
    
    # 5. RAG Analysis
    rag_analysis = "RAG Engine unavailable (check logs/API Key)."
    if rag_engine:
        rag_analysis = rag_engine.analyze(detections)
    
    return {
        "filename": file.filename,
        "image_path": temp_path,
        "detections": detections,
        "flaws": flaws,
        "stride_report": stride_report,
        "mitre_report": mitre_report,
        "owasp_report": owasp_report,
        "rag_analysis": rag_analysis
    }

@app.post("/generate-report")
def generate_report(analysis: AnalysisResultModel):
    # Convert Pydantic model to dict
    analysis_dict = analysis.dict()
    pdf_filename = generate_pdf_report(analysis_dict)
    return FileResponse(pdf_filename, media_type='application/pdf', filename=pdf_filename)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
