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
      background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
      font-family: 'Inter', 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
      padding: 0;
      box-sizing: border-box;
    }

    .card {
      background: transparent;
      box-shadow: none;
      width: 100%;
      max-width: none;
      padding: 2rem;
      box-sizing: border-box;
      text-align: center;
      display: flex;
      flex-direction: column;
      align-items: center;
    }

    @keyframes slideUp {
      from { transform: translateY(20px); opacity: 0; }
      to { transform: translateY(0); opacity: 1; }
    }

    h1 {
      color: #2d3748;
      font-size: 2.5rem;
      margin-bottom: 0.5rem;
      font-weight: 700;
    }

    h2 {
      color: #4a5568;
      font-size: 1.5rem;
      margin-bottom: 2rem;
      font-weight: 500;
    }

    .upload-box {
      border: 3px dashed #cbd5e0;
      border-radius: 12px;
      padding: 4rem 2rem;
      cursor: pointer;
      transition: all 0.3s ease;
      background: #f7fafc;
    }

    .upload-box:hover {
      border-color: #4299e1;
      background: #ebf8ff;
    }

    .upload-icon {
      font-size: 4rem;
      color: #a0aec0;
      margin-bottom: 1rem;
    }

    .file-input {
      display: none;
    }

    .btn {
      background: #4299e1;
      color: white;
      border: none;
      padding: 12px 32px;
      border-radius: 8px;
      font-size: 1.1rem;
      font-weight: 600;
      cursor: pointer;
      transition: transform 0.2s, box-shadow 0.2s;
      margin-top: 2rem;
    }

    .btn:hover {
      background: #3182ce;
      transform: translateY(-2px);
      box-shadow: 0 4px 6px rgba(66, 153, 225, 0.4);
    }

    .btn-secondary {
      background: #edf2f7;
      color: #4a5568;
    }

    .btn-secondary:hover {
      background: #e2e8f0;
    }

    .preview-image {
      max-width: 100%;
      max-height: 400px;
      border-radius: 8px;
      margin-bottom: 2rem;
      box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }

    .loader {
      border: 4px solid #f3f3f3;
      border-top: 4px solid #4299e1;
      border-radius: 50%;
      width: 50px;
      height: 50px;
      animation: spin 1s linear infinite;
      margin: 2rem auto;
    }

    @keyframes spin {
      0% { transform: rotate(0deg); }
      100% { transform: rotate(360deg); }
    }
    .results-grid {
      display: grid;
      grid-template-columns: 1.5fr 3fr;
      gap: 2rem;
      text-align: left;
      width: 100%;
      margin-top: 2rem;
    }

    @media (max-width: 1000px) {
      .results-grid {
        grid-template-columns: 1fr;
      }
    }

    .flaw-item {
      background: #fff5f5;
      border-left: 4px solid #f56565;
      padding: 1rem;
      margin-bottom: 1rem;
      border-radius: 0 8px 8px 0;
      color: #c53030;
    }

    .detection-tag {
      display: inline-block;
      background: #ebf8ff;
      color: #2c5282;
      padding: 0.5rem 1rem;
      border-radius: 20px;
      margin: 0.25rem;
      font-weight: 500;
      font-size: 0.9rem;
    }
    
    .error-msg {
        color: #e53e3e;
        font-size: 1.2rem;
        margin-bottom: 2rem;
    }
    .stride-category {
      background: #f7fafc;
      border-radius: 8px;
      padding: 1rem;
      margin-bottom: 0.5rem;
    }
    
    .stride-title {
      font-weight: 700;
      color: #4a5568;
      margin-bottom: 0.5rem;
      display: flex;
      align-items: center;
    }

    .stride-risk {
      font-size: 0.9rem;
      color: #e53e3e;
      margin-bottom: 0.25rem;
      padding-left: 1rem;
      position: relative;
    }

    .stride-risk::before {
      content: "•";
      color: #e53e3e;
      position: absolute;
      left: 0;
    }

    details {
      margin-bottom: 1rem;
      border: 1px solid #e2e8f0;
      border-radius: 8px;
      overflow: hidden;
      background: white;
    }

    summary {
      background: #f7fafc;
      padding: 1rem;
      cursor: pointer;
      font-weight: 600;
      color: #2d3748;
      display: flex;
      justify-content: space-between;
      align-items: center;
      list-style: none; /* Hide default triangle */
    }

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

    .details-content {
      padding: 1rem;
      background: white;
      border-top: 1px solid #e2e8f0;
    }
  `;

  private renderReportSection(title: string, report: Record<string, string[]> | undefined) {
    if (!report) return null;
    
    const hasIssues = Object.values(report).some(r => r.length > 0);
    const riskCount = Object.values(report).reduce((acc, curr) => acc + curr.length, 0);
    
    return html`
      <details ?open=${hasIssues}>
        <summary>
          <span>${title} ${hasIssues ? html`<span style="color: #e53e3e; font-size: 0.8rem; margin-left: 0.5rem;">(${riskCount} riscos)</span>` : ''}</span>
        </summary>
        <div class="details-content">
          ${Object.entries(report).map(([category, risks]) => {
            if (risks.length === 0) return null;
            return html`
              <div class="stride-category">
                <div class="stride-title">${category}</div>
                ${risks.map(risk => html`<div class="stride-risk">${risk}</div>`)}
              </div>
            `;
          })}
          ${!hasIssues
            ? html`<div style="color: #38a169; padding: 0.5rem;">✅ Nenhuma ameaça detectada nesta categoria.</div>` 
            : ''}
        </div>
      </details>
    `;
  }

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
    return html`
      <div class="card">
        <h1>Security Arch Analysis</h1>
        
        ${this.state === "upload" ? this.renderUpload() :
          this.state === "analyzing" ? this.renderAnalyzing() :
          this.state === "success" ? this.renderSuccess() :
          this.renderError()}
      </div>
    `;
  }

  renderUpload() {
    return html`
      <h2>Upload a system diagram to detect security flaws</h2>
      <label class="upload-box">
        <input type="file" class="file-input" accept="image/*" @change=${this.handleFileChange} />
        <div class="upload-icon">📁</div>
        <p>Click to browse or drag & drop</p>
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
      <h2>Análise Completa</h2>
      ${this.imageUrl ? html`<img src=${this.imageUrl} class="preview-image" alt="Analyzed Diagram" />` : ''}
      
      <div style="display: flex; gap: 1rem; margin-bottom: 2rem;">
        <button class="btn" @click=${this.reset}>Nova Análise</button>
        <button class="btn btn-secondary" @click=${this.downloadReport}>📄 Baixar Relatório PDF</button>
      </div>

      <div class="results-grid">
        <div>
          <h3 style="color: #2d3748; margin-bottom: 1rem;">Componentes Detectados</h3>
          <div>
            ${this.result?.detections.map(d => html`
              <span class="detection-tag">${d.class_name} ${Math.round(d.confidence * 100)}%</span>
            `)}
          </div>

          <h3 style="color: #2d3748; margin-bottom: 1rem; margin-top: 2rem;">Avaliação de Segurança</h3>
          ${this.result?.flaws.length ? 
            html`${this.result.flaws.map(f => html`<div class="flaw-item">${f}</div>`)}` :
            html`<div style="color: #38a169; padding: 1rem; background: #f0fff4; border-radius: 8px;">✅ Nenhuma falha óbvia detectada.</div>`
          }
        </div>

        <div>
          ${this.renderReportSection("Modelo de Ameaças STRIDE", this.result?.stride_report)}
          ${this.renderReportSection("Análise MITRE ATT&CK", this.result?.mitre_report)}
          ${this.renderReportSection("Análise OWASP Top 10", this.result?.owasp_report)}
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
