from fpdf import FPDF
from datetime import datetime
import unicodedata

class PDFReportGenerator(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 15)
        title = self.sanitize_text('Relatório de Análise de Segurança de Arquitetura')
        self.cell(0, 10, title, 0, 1, 'C')
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Página {self.page_no()}', 0, 0, 'C')

    def sanitize_text(self, text):
        if not isinstance(text, str):
            text = str(text)
        # Normalize unicode characters (NFC forms composed characters which is better for latin-1)
        text = unicodedata.normalize('NFC', text)
        # Replace common unicode chars that might still fail or look bad
        text = text.replace('\u2022', '-')
        text = text.replace('•', '-')
        # Encode to latin-1, replacing errors to avoid crash
        return text.encode('latin-1', 'replace').decode('latin-1')

    def chapter_title(self, title):
        title = self.sanitize_text(title)
        self.set_font('Arial', 'B', 12)
        self.set_fill_color(200, 220, 255)
        self.cell(0, 10, title, 0, 1, 'L', 1)
        self.ln(4)

    def chapter_body(self, body):
        body = self.sanitize_text(body)
        self.set_font('Arial', '', 12)
        self.multi_cell(0, 10, body)
        self.ln()
    
    def section_list(self, items):
        self.set_font('Arial', '', 10)
        for item in items:
            item = self.sanitize_text(item)
            self.cell(10) # Indent
            self.multi_cell(0, 8, f"- {item}")
        self.ln(2)

    def risk_category(self, category, items):
        if not items:
            return
            
        category = self.sanitize_text(category)
        self.set_font('Arial', 'B', 11)
        self.set_text_color(100, 100, 100)
        self.cell(0, 8, category, 0, 1)
        self.set_text_color(0, 0, 0)
        
        self.set_font('Arial', '', 10)
        for item in items:
            item = self.sanitize_text(item)
            self.set_text_color(200, 0, 0) # Red for risks
            self.cell(10)
            self.multi_cell(0, 8, f"- {item}")
            self.set_text_color(0, 0, 0)
        self.ln(2)

def generate_pdf_report(analysis_result):
    pdf = PDFReportGenerator()
    pdf.add_page()
    
    # Meta info
    pdf.set_font('Arial', '', 10)
    
    filename_txt = pdf.sanitize_text(f"Arquivo Analisado: {analysis_result.get('filename', 'Desconhecido')}")
    pdf.cell(0, 10, filename_txt, 0, 1)
    
    date_txt = pdf.sanitize_text(f"Data da Análise: {datetime.now().strftime('%d/%m/%Y %H:%M')}")
    pdf.cell(0, 10, date_txt, 0, 1)
    
    pdf.ln(5)

    # 0. Uploaded Image
    image_path = analysis_result.get('image_path')
    if image_path:
        try:
            # Center image, keep aspect ratio, max width 170mm
            pdf.image(image_path, x=20, w=170) 
            pdf.ln(10)
        except Exception as e:
            print(f"Error adding image to PDF: {e}")
            pdf.cell(0, 10, pdf.sanitize_text("(Imagem não disponível)"), 0, 1)
            pdf.ln(5)

    # 1. Executive Summary / General Flaws
    pdf.chapter_title("Sumário Executivo e Falhas Gerais")
    flaws = analysis_result.get('flaws', [])
    if flaws:
        pdf.section_list(flaws)
    else:
        pdf.chapter_body("Nenhuma falha crítica óbvia detectada na análise inicial.")

    # 2. RAG Analysis (Contextual Logic) is now the MAIN report
    rag_text = analysis_result.get('rag_analysis')
    if rag_text and "unavailable" not in rag_text:
        pdf.chapter_title("Relatório Detalhado de Segurança (IA)")
        pdf.set_font('Arial', '', 11)
        # RAG output is markdown-like, simple print for now
        pdf.multi_cell(0, 6, pdf.sanitize_text(rag_text))
    else:
        pdf.chapter_body("Análise detalhada indisponível ou falha na conexão com a IA.")
    
    pdf.ln(5)



    # Footer Disclaimer
    pdf.ln(10)
    pdf.set_font('Arial', 'I', 8)
    pdf.set_text_color(128, 128, 128)
    disclaimer = pdf.sanitize_text("Aviso Legal: Este relatório é gerado automaticamente por um sistema de IA e não substitui uma auditoria de segurança profissional. Verifique todas as descobertas manualmente.")
    pdf.multi_cell(0, 5, disclaimer)

    output_filename = f"report_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"
    # Actually, let's just save it in current directory to serve it
    pdf.output(output_filename, 'F')
    return output_filename
