import { LitElement, html, css } from "lit";
import { customElement, state } from "lit/decorators.js";
import { uploadImage, type AnalysisResult } from "./api.ts";

@customElement("analysis-app")
export class AnalysisApp extends LitElement {
  @state()
  private state: "upload" | "analyzing" | "success" | "error" = "upload";

  @state()
  private result: AnalysisResult | null = null;

  @state()
  private errorMsg: string | null = null;

  @state()
  private imageUrl: string | null = null;

  static styles = css`
    :host {
      display: block;
      min-height: 100vh;
      background: #f0f2f5;
      font-family: 'Inter', system-ui, -apple-system, sans-serif;
      color: #1a202c;
      padding-bottom: 3rem;
    }

    .container {
      max-width: 1200px;
      margin: 0 auto;
      padding: 0 1rem;
    }

    header {
      background: white;
      padding: 1.5rem 0;
      box-shadow: 0 1px 3px rgba(0,0,0,0.05);
      margin-bottom: 2rem;
    }

    .header-content {
      display: flex;
      justify-content: space-between;
      align-items: center;
    }

    h1 {
      margin: 0;
      font-size: 1.5rem;
      color: #2d3748;
      font-weight: 700;
      display: flex;
      align-items: center;
      gap: 0.75rem;
    }
    
    h1::before {
      content: "🛡️";
      font-size: 1.8rem;
    }

    .card {
      background: white;
      border-radius: 16px;
      box-shadow: 0 4px 6px rgba(0,0,0,0.02);
      padding: 2rem;
      margin-bottom: 1.5rem;
      border: 1px solid rgba(0,0,0,0.02);
      transition: transform 0.2s;
    }

    .btn {
      background: #3182ce;
      color: white;
      border: none;
      padding: 0.75rem 1.5rem;
      border-radius: 8px;
      font-weight: 600;
      cursor: pointer;
      font-size: 0.95rem;
      display: inline-flex;
      align-items: center;
      gap: 0.5rem;
      transition: all 0.2s;
    }

    .btn:hover {
      background: #2b6cb0;
      transform: translateY(-1px);
    }

    .btn-secondary {
      background: #e2e8f0;
      color: #4a5568;
    }
    .btn-secondary:hover { background: #cbd5e0; }

    .upload-section {
      text-align: center;
      padding: 4rem 2rem;
    }
    
    .upload-box {
      border: 2px dashed #cbd5e0;
      border-radius: 16px;
      padding: 3rem;
      cursor: pointer;
      background: #f7fafc;
      transition: all 0.2s;
      display: inline-block;
      min-width: 300px;
    }
    .upload-box:hover {
      border-color: #3182ce;
      background: #ebf8ff;
    }
    
    .upload-icon {
      font-size: 3rem;
      display: block;
      margin-bottom: 1rem;
    }

    .file-input {
      display: none;
    }

    /* Dashboard Grid */
    .dashboard-grid {
      display: grid;
      grid-template-columns: 350px 1fr;
      gap: 2rem;
      align-items: start;
    }

    @media(max-width: 900px) {
      .dashboard-grid { grid-template-columns: 1fr; }
    }

    .side-panel {
      display: flex;
      flex-direction: column;
      gap: 1.5rem;
    }

    .preview-image {
      width: 100%;
      border-radius: 12px;
      margin-bottom: 0;
      display: block;
      border: 1px solid #e2e8f0;
    }

    .stat-card {
      background: white;
      padding: 1.5rem;
      border-radius: 12px;
      border: 1px solid #e2e8f0;
    }

    .section-title {
      font-size: 0.85rem;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: #718096;
      font-weight: 700;
      margin-bottom: 1rem;
      display: block;
    }

    .tags-container {
      display: flex;
      flex-wrap: wrap;
      gap: 0.5rem;
    }

    .detection-tag {
      background: #eff6ff;
      color: #2b6cb0;
      padding: 0.4rem 0.8rem;
      border-radius: 6px;
      font-size: 0.85rem;
      font-weight: 600;
      display: flex;
      align-items: center;
      gap: 0.4rem;
    }

    /* Severity Alerts */
    .alert-box {
      background: #fff5f5;
      border-left: 4px solid #f56565;
      padding: 1rem;
      border-radius: 4px;
      margin-bottom: 0.75rem;
    }
    .alert-title {
      color: #c53030;
      font-weight: 700;
      font-size: 0.95rem;
      margin-bottom: 0.25rem;
    }
    .alert-desc {
      color: #e53e3e;
      font-size: 0.9rem;
    }

    /* Accordions */
    details {
      background: white;
      border: 1px solid #e2e8f0;
      border-radius: 8px;
      margin-bottom: 1rem;
      overflow: hidden;
    }
    summary {
      padding: 1rem 1.5rem;
      cursor: pointer;
      font-weight: 600;
      display: flex;
      justify-content: space-between;
      align-items: center;
      background: #f8fafc;
      transition: background 0.2s;
    }
    summary:hover { background: #f1f5f9; }
    
    summary::-webkit-details-marker {
      display: none;
    }

    summary::after {
      content: "+";
      font-size: 1.5rem;
      color: #a0aec0;
      font-weight: 300;
      transition: transform 0.2s;
    }

    details[open] summary::after {
      transform: rotate(45deg);
    }
    
    .report-badge {
      font-size: 0.75rem;
      background: #e2e8f0;
      padding: 0.2rem 0.6rem;
      border-radius: 12px;
      color: #64748b;
    }
    .report-badge.danger {
      background: #fee2e2;
      color: #ef4444;
    }

    .details-content {
      padding: 1.5rem;
      border-top: 1px solid #e2e8f0;
      line-height: 1.6;
      color: #4a5568;
    }

    ul.clean-list {
      list-style: none;
      padding: 0;
      margin: 0;
    }
    ul.clean-list li {
      padding: 0.5rem 0;
      border-bottom: 1px dashed #e2e8f0;
    }
    ul.clean-list li:last-child { border-bottom: none; }

    /* RAG Box */
    .rag-box {
      background: #f0f9ff;
      border: 1px solid #bae6fd;
      border-radius: 12px;
      padding: 1.5rem;
      margin-top: 2rem;
    }
    .rag-header {
      display: flex;
      align-items: center;
      gap: 0.75rem;
      margin-bottom: 1rem;
      color: #0369a1;
      font-weight: 700;
    }
    .rag-content {
      color: #334155;
      font-size: 0.95rem;
      line-height: 1.7;
      white-space: pre-wrap;
    }
    
    .loader {
      border: 4px solid #e2e8f0;
      border-top: 4px solid #3182ce;
      border-radius: 50%;
      width: 40px;
      height: 40px;
      animation: spin 1s linear infinite;
      margin: 2rem auto;
    }
    @keyframes spin { from{transform:rotate(0deg)} to{transform:rotate(360deg)} }
    
    .error-msg {
        color: #e53e3e;
        font-size: 1.2rem;
        margin-bottom: 2rem;
    }
  `;



  private async handleFileChange(e: Event) {
    const input = e.target as HTMLInputElement;
    if (input.files && input.files[0]) {
      const file = input.files[0];
      this.imageUrl = URL.createObjectURL(file);
      this.state = "analyzing";
      this.errorMsg = null;

      try {
        this.result = await uploadImage(file);
        this.state = "success";
      } catch (err) {
        this.errorMsg = "Connection failed. Is the backend running?";
        this.state = "error";
        console.error(err);
      }
    }
    // Reset input so same file can be selected again if needed
    input.value = '';
  }

  private reset() {
    this.state = "upload";
    this.result = null;
    this.imageUrl = null;
    this.errorMsg = null;
  }

  render() {
    // If state is success, we render the full dashboard without the centered card wrapper
    if (this.state === "success") {
      return this.renderSuccess();
    }

    // For other states (upload, analysis, error), use the centered card
    return html`
      <div class="container" style="display: flex; justify-content: center; align-items: center; min-height: 100vh;">
        <div class="card" style="max-width: 600px;">
          <h1>Security Analyser</h1>
          ${this.state === "upload" ? this.renderUpload() :
            this.state === "analyzing" ? this.renderAnalyzing() :
            this.renderError()}
        </div>
      </div>
    `;
  }

  renderUpload() {
    return html`
      <h2>Upload a system diagram to detect security flaws</h2>
      <label class="upload-box">
        <input type="file" class="file-input" accept="image/*" @change=${this.handleFileChange} />
        <span class="upload-icon">📁</span>
        <p style="margin: 0; font-weight: 500; font-size: 1.1rem;">Click to browse or drag & drop</p>
        <p style="font-size: 0.9rem; color: #a0aec0; margin-top: 0.5rem">Supports JPG, PNG</p>
      </label>
    `;
  }

  renderAnalyzing() {
    return html`
      <h2>Analyzing Architecture...</h2>
      ${this.imageUrl ? html`<img src=${this.imageUrl} class="preview-image" alt="Analyzing" />` : ''}
      <div class="loader"></div>
      <p>Identifying components and potential vulnerabilities</p>
    `;
  }

  private async downloadReport() {
    if (!this.result) return;
    
    try {
      this.state = "analyzing"; // Show loading state
      const response = await fetch('http://localhost:8000/generate-report', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(this.result)
      });
      
      if (!response.ok) throw new Error("Falha ao gerar relatório PDF");
      
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `Relatorio_Seguranca_${new Date().toISOString().slice(0,10)}.pdf`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(url);
      
      this.state = "success";
    } catch (err) {
      console.error(err);
      this.errorMsg = "Erro ao baixar relatório.";
      this.state = "error";
    }
  }

  renderSuccess() {
    return html`
      <header>
        <div class="container header-content">
          <h1>Security Analyser</h1>
          <div style="display: flex; gap: 0.5rem;">
            <button class="btn btn-secondary" @click=${this.reset}>↺ Nova Análise</button>
            <button class="btn" @click=${this.downloadReport}>📄 Baixar PDF</button>
          </div>
        </div>
      </header>

      <div class="container">
        <div class="dashboard-grid">
          
          <!-- Left Panel: Image & Summary -->
          <div class="side-panel">
            <div class="card" style="padding: 0; overflow: hidden; border: none;">
               ${this.imageUrl ? html`<img src=${this.imageUrl} class="preview-image" alt="Analyzed Diagram" />` : ''}
            </div>

            <div class="stat-card">
              <span class="section-title">Componentes Detectados</span>
              <div class="tags-container">
                ${this.result?.detections.map(d => html`
                  <span class="detection-tag">
                    <span style="opacity: 0.7;">📦</span> ${d.class_name} <span style="font-size: 0.75rem; opacity: 0.7;">${Math.round(d.confidence * 100)}%</span>
                  </span>
                `)}
              </div>
            </div>


          </div>

          <!-- Right Panel: Detailed Reports -->
          <div class="main-panel">
            <h2 style="font-size: 1.25rem; margin-top: 0;">Análise de Segurança</h2>
            
            <!-- RAG AI Insight -->
            ${this.result?.rag_analysis ? html`
              <div class="rag-box">
                <div class="rag-header">
                  <span>🤖 Relatório de Segurança (IA)</span>
                </div>
                <div class="rag-content">${this.result.rag_analysis}</div>
              </div>
            ` : html`<p style="color: #718096; font-style: italic;">Nenhuma análise gerada.</p>`}

          
          </div>
        </div>
      </div>
    `;
  }

  renderError() {
    return html`
      <h2 style="color: #e53e3e">Analysis Failed</h2>
      <p class="error-msg">${this.errorMsg}</p>
      <button class="btn btn-secondary" @click=${this.reset}>Try Again</button>
    `;
  }
}

declare global {
  interface HTMLElementTagNameMap {
    "analysis-app": AnalysisApp;
  }
}
