import os
from fpdf import FPDF
from datetime import datetime

class SecurityReport(FPDF):
    def header(self):
        # Cabeçalho com foco em auditoria técnica
        self.set_font("helvetica", "B", 12)
        self.set_text_color(44, 62, 80)
        self.cell(0, 10, "RELATÓRIO DE AUDITORIA DE SEGURANÇA - SEI", 0, 1, "C")
        self.set_font("helvetica", "I", 8)
        self.cell(0, 5, f"Gerado em: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}", 0, 1, "C")
        self.ln(10)

    def footer(self):
        self.set_y(-15)
        self.set_font("helvetica", "I", 8)
        self.cell(0, 10, f"Página {self.page_no()}", 0, 0, "C")

def generate_pdf_report(analysis_dict: dict):
    """
    Gera o PDF final com base na análise RAG validada.
    """
    pdf = SecurityReport()
    pdf.add_page()
    
    # 1. Ativos Identificados em Recife
    pdf.set_font("helvetica", "B", 14)
    pdf.set_fill_color(240, 240, 240)
    pdf.cell(0, 10, " 1. Inventário de Ativos", 0, 1, "L", fill=True)
    
    pdf.set_font("helvetica", "", 11)
    components = analysis_dict.get("detections", [])
    for comp in components:
        # Handle both string (old) and dict (new) formats
        name = comp.get("class_name", "Unknown") if isinstance(comp, dict) else str(comp)
        conf = f" ({int(comp.get('confidence', 0)*100)}%)" if isinstance(comp, dict) and "confidence" in comp else ""
        pdf.cell(0, 8, f"  > {name}{conf}", 0, 1, "L")
    
    pdf.ln(5)

    # 2. Análise de Vulnerabilidades (STRIDE)
    pdf.set_font("helvetica", "B", 14)
    pdf.cell(0, 10, " 2. Análise Detalhada de Riscos", 0, 1, "L", fill=True)
    
    pdf.set_font("helvetica", "", 10)
    rag_text = analysis_dict.get("rag_analysis", "Dados insuficientes.")
    
    # Formatação especial para os riscos identificados pela IA
    pdf.multi_cell(0, 6, rag_text.strip())
    
    pdf.ln(10)
    
    # 3. Termo de Responsabilidade Técnica
    pdf.set_font("helvetica", "B", 10)
    pdf.cell(0, 5, "Contexto: Auditoria Local - Pernambuco/BR", 0, 1, "L")
    pdf.set_font("helvetica", "I", 9)
    pdf.multi_cell(0, 5, "Este documento é confidencial e destinado exclusivamente para revisão de arquitetura de segurança.")

    # Salvamento dinâmico no SSD do M4 Pro
    filename = f"auditoria_sei_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    pdf.output(filename)
    
    return filename