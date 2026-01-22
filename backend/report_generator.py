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

    # 1. Executive Summary / General Flaws
    pdf.chapter_title("Sumário Executivo e Falhas Gerais")
    flaws = analysis_result.get('flaws', [])
    if flaws:
        pdf.section_list(flaws)
    else:
        pdf.chapter_body("Nenhuma falha crítica óbvia detectada na análise inicial.")

    # 2. STRIDE
    pdf.chapter_title("Análise STRIDE")
    stride = analysis_result.get('stride_report', {})
    has_stride = False
    for category, risks in stride.items():
        if risks:
            pdf.risk_category(category, risks)
            has_stride = True
    if not has_stride:
        pdf.chapter_body("Nenhuma ameaça STRIDE detectada.")

    # 3. MITRE
    pdf.chapter_title("Análise MITRE ATT&CK")
    mitre = analysis_result.get('mitre_report', {})
    has_mitre = False
    for category, risks in mitre.items():
        if risks:
            pdf.risk_category(category, risks)
            has_mitre = True
    if not has_mitre:
        pdf.chapter_body("Nenhuma técnica MITRE detectada.")

    # 4. OWASP
    pdf.chapter_title("Análise OWASP Top 10")
    owasp = analysis_result.get('owasp_report', {})
    has_owasp = False
    for category, risks in owasp.items():
        if risks:
            pdf.risk_category(category, risks)
            has_owasp = True
    if not has_owasp:
        pdf.chapter_body("Nenhuma vulnerabilidade OWASP detectada.")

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
