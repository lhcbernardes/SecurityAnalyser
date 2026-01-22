from fastapi import FastAPI, File, UploadFile
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import os
from detector import YOLODetector
from logic import analyze_flaws, analyze_stride, analyze_mitre, analyze_owasp
from report_generator import generate_pdf_report
from pydantic import BaseModel
from typing import List, Dict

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

class AnalysisResultModel(BaseModel):
    filename: str
    detections: List[Dict]
    flaws: List[str]
    stride_report: Dict[str, List[str]]
    mitre_report: Dict[str, List[str]]
    owasp_report: Dict[str, List[str]]

@app.get("/")
def read_root():
    return {"message": "Security Analyser Backend is Running"}

@app.post("/analyze")
async def analyze_image(file: UploadFile = File(...)):
    contents = await file.read()
    
    # 1. Detect objects
    detections = detector.detect(contents)
    
    # 2. Analyze logic flaws
    flaws = analyze_flaws(detections)
    
    # 3. STRIDE Analysis
    stride_report = analyze_stride(detections)

    # 4. MITRE & OWASP Analysis
    mitre_report = analyze_mitre(detections)
    owasp_report = analyze_owasp(detections)
    
    return {
        "filename": file.filename,
        "detections": detections,
        "flaws": flaws,
        "stride_report": stride_report,
        "mitre_report": mitre_report,
        "owasp_report": owasp_report
    }

@app.post("/generate-report")
def generate_report(analysis: AnalysisResultModel):
    # Convert Pydantic model to dict
    analysis_dict = analysis.dict()
    pdf_filename = generate_pdf_report(analysis_dict)
    return FileResponse(pdf_filename, media_type='application/pdf', filename=pdf_filename)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
