import os
import uvicorn
import asyncio
import time
import shutil
from fastapi import FastAPI, File, UploadFile, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from pydantic import BaseModel
from typing import List, Dict, Optional

# Importação dos módulos customizados
from detector import YOLODetector
from rag_engine import SecurityAnalyzer
from report_generator import generate_pdf_report
from logger_setup import log_vulnerability

load_dotenv()

app = FastAPI(title="Security Architecture Analyzer API")

# Configuração de CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Caminhos de ficheiros
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(os.path.dirname(BASE_DIR), "model")
TEMP_DIR = os.path.join(BASE_DIR, "temp")
os.makedirs(TEMP_DIR, exist_ok=True)

# Inicialização dos Motores
detector = YOLODetector(
    os.path.join(MODEL_DIR, "yolov3.cfg"), 
    os.path.join(MODEL_DIR, "yolov3.weights"), 
    os.path.join(MODEL_DIR, "coco.names")
)

try:
    security_analyzer = SecurityAnalyzer(detector)
    print("✅ Security Analyzer iniciado com suporte a Metal (MPS).")
except Exception as e:
    print(f"⚠️ Erro ao iniciar Security Analyzer: {e}")
    security_analyzer = None

# --- ROTINA DE LIMPEZA AUTOMÁTICA ---
async def cleanup_temp_files(interval_seconds: int = 3600):
    """
    Tarefa em segundo plano que remove ficheiros com mais de 1 hora.
    """
    while True:
        await asyncio.sleep(interval_seconds)
        now = time.time()
        print(f"🧹 Iniciando limpeza automática em {TEMP_DIR}...")
        for f in os.listdir(TEMP_DIR):
            f_path = os.path.join(TEMP_DIR, f)
            # Remove ficheiros criados há mais de 60 minutos
            if os.stat(f_path).st_mtime < now - 3600:
                try:
                    if os.path.isfile(f_path) or os.path.islink(f_path):
                        os.unlink(f_path)
                    elif os.path.isdir(f_path):
                        shutil.rmtree(f_path)
                    print(f"🗑️ Removido: {f}")
                except Exception as e:
                    print(f"❌ Erro ao eliminar {f_path}: {e}")

@app.on_event("startup")
async def startup_event():
    # Inicia a tarefa de limpeza assim que o servidor arranca
    asyncio.create_task(cleanup_temp_files())

# --- ENDPOINTS ---

class AnalysisResultModel(BaseModel):
    filename: str
    image_path: Optional[str] = None
    detections: List[Dict]
    rag_analysis: Optional[str] = None

@app.post("/analyze", response_model=AnalysisResultModel)
async def analyze_image(file: UploadFile = File(...)):
    if not security_analyzer:
        raise HTTPException(status_code=503, detail="Motor de análise indisponível.")

    contents = await file.read()
    temp_path = os.path.join(TEMP_DIR, f"analysis_{file.filename}")
    
    with open(temp_path, "wb") as f:
        f.write(contents)
    
    try:
        # Inventário validado e análise RAG limpa
        validated_inventory = security_analyzer.get_inventory_from_image(contents)
        analysis_report = security_analyzer.final_analysis(contents)
        log_vulnerability(validated_inventory, analysis_report)
    except Exception as e:
        analysis_report = f"Erro no processamento: {str(e)}"
        validated_inventory = []

    return {
        "filename": file.filename,
        "image_path": temp_path,
        "detections": validated_inventory,
        "rag_analysis": analysis_report
    }

@app.post("/generate-report")
def export_pdf(analysis: AnalysisResultModel, background_tasks: BackgroundTasks):
    try:
        pdf_filename = generate_pdf_report(analysis.dict())
        # Opcional: Adiciona tarefa para remover o PDF após o envio para o utilizador
        # background_tasks.add_task(os.unlink, pdf_filename)
        return FileResponse(
            pdf_filename, 
            media_type='application/pdf', 
            filename=f"Relatorio_{analysis.filename}.pdf"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao gerar PDF: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
