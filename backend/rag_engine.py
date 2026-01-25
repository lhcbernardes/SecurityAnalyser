import os
from typing import List, Dict
import easyocr
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.llms import GPT4All
from langchain_chroma import Chroma
from detector import YOLODetector

class SecurityAnalyzer:
    def __init__(self, detector: YOLODetector):
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.db_dir = os.path.join(self.base_dir, "db")
        
        # Otimização Metal (MPS) para o chip M4 Pro
        self.embeddings = HuggingFaceEmbeddings(
            model_name="all-MiniLM-L6-v2",
            model_kwargs={'device': 'mps'} 
        )
        self.vector_store = Chroma(persist_directory=self.db_dir, embedding_function=self.embeddings)
        self.llm = GPT4All(model="mistral-7b-openorca.Q4_0.gguf")
        self.detector = detector

    def get_inventory_from_image(self, image_bytes) -> List[Dict]:
        """Identifica componentes isolando AWS de Azure (Figura 2)."""
        reader = easyocr.Reader(['en', 'pt'], gpu=True) 
        ocr_text = " ".join(reader.readtext(image_bytes, detail=0)).lower()

        final_inventory = []
        def make_obj(name, conf):
            return {"class_name": name, "confidence": conf, "box": [0,0,0,0], "class_id": -1}

        # Dicionário Multi-Cloud Exclusivo
        aws_map = {'rds': 'AWS RDS', 's3': 'AWS S3', 'ec2': 'AWS EC2', 'efs': 'AWS EFS'}
        azure_map = {'entra': 'Azure Entra ID', 'apim': 'Azure API Mgmt', 'logic': 'Azure Logic Apps'}

        # Prioriza Azure se houver termos Microsoft (Figura 2)
        is_azure = any(x in ocr_text for x in ['azure', 'microsoft', 'entra', 'logic'])
        
        for key, name in (azure_map.items() if is_azure else aws_map.items()):
            if key in ocr_text:
                final_inventory.append(make_obj(name, 0.95))

        # Regra SEI: EFS mata S3
        if "sei" in ocr_text and any("EFS" in i['class_name'] for i in final_inventory):
            final_inventory = [i for i in final_inventory if "S3" not in i['class_name']]

        return final_inventory

    def sanitize_context(self, context: str, inventory: List[str]) -> str:
        """Remoção agressiva de riscos 'órfãos' (sem componente no inventário)."""
        paragraphs = context.split('\n\n')
        sanitized = []
        
        # Matriz de Relação Obrigatória: Risco -> Componente
        mapping = {
            'pre-signed': 's3',
            'urls assinadas': 's3',
            'cross-account': 'iam',
            'token theft': 'entra',
            'mfa bypass': 'entra'
        }
        
        inv_str = " ".join(inventory).lower()
        for p in paragraphs:
            keep = True
            for risk_key, component_key in mapping.items():
                # Se o parágrafo fala do risco X, mas o componente Y não existe, descarte
                if risk_key in p.lower() and component_key not in inv_str:
                    keep = False
                    break
            if keep: sanitized.append(p)
        return "\n\n".join(sanitized)

    def final_analysis(self, image_bytes) -> str:
        inventory_objs = self.get_inventory_from_image(image_bytes)
        inventory_names = [item['class_name'] for item in inventory_objs]
        if not inventory_names: return "Nenhum componente detectado."

        # RAG isolado por provedor
        provider = "Azure" if "Azure" in inventory_names[0] else "AWS"
        raw_context = self.vector_store.similarity_search(f"Riscos {provider}: {inventory_names}", k=3)
        context_text = "\n".join([d.page_content for d in raw_context])
        clean_context = self.sanitize_context(context_text, inventory_names)
        
        prompt = f"""AUDITORIA {provider.upper()} - RECIFE/PE
---
INVENTÁRIO REAL: {", ".join(inventory_names)}
BASE CONHECIMENTO: {clean_context}

### TAREFA:
Gere um relatório STRIDE. 
REGRA CRÍTICA: Se o risco for de 'URLs Assinadas' e não houver 'S3', IGNORE. 
Foque em riscos reais de {inventory_names[0]}.

RELATÓRIO:
1. COMPONENTE: {inventory_names[0]}
+- RISCO IDENTIFICADO:"""
        
        return self.llm.invoke(prompt)