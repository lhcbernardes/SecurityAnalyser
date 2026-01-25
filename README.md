# Security Analyser

Bem-vindo ao **Security Analyser**, uma ferramenta de análise de segurança automatizada para arquiteturas de sistemas. Este projeto utiliza Inteligência Artificial e **RAG (Retrieval-Augmented Generation)** para identificar componentes em diagramas de arquitetura e avaliá-los contra modelos de ameaças conhecidos (STRIDE, MITRE, OWASP) usando uma base de conhecimento contextual.

## 📋 Pré-requisitos

Certifique-se de ter instalado em sua máquina:

-   **Python 3.8+**
-   **Node.js 16+** & **npm**

## ✨ Novas Funcionalidades (Atualizado)

### 📊 Dashboard de Auditoria (Streamlit)
Visualização executiva do histórico de auditorias, KPIs e distribuição de provedores de nuvem.
- **Métricas em tempo real** (Total de Auditorias, Provedor Principal).
- **Gráficos interativos** com Plotly.
- **Histórico detalhado** de todas as análises realizadas.

### 🧠 Motor de Análise Híbrido (YOLO + OCR)
Novo pipeline de detecção para maior precisão:
1.  **Visão Computacional (YOLO)**: Detecta ícones e formas.
2.  **Leitura de Diagramas (EasyOCR)**: Extrai rótulos de texto para validar componentes (ex: distingue "RDS" de um "Database" genérico).
3.  **Regras de Coerência**: Prioriza serviços corretos baseados no contexto (ex: EFS > S3 em arquiteturas SEI).
4.  **Suporte Multi-Cloud**: Detecta e categoriza serviços AWS e Azure.

### 🛡️ Auditoria & Logging
- **Histórico Persistente**: Todas as análises são salvas em `security_audit_history.json`.
- **Sanitização de Contexto**: O RAG agora filtra alucinações, garantindo que riscos de serviços não detectados (ex: S3) não apareçam no relatório final.

---

## 🚀 Configuração e Execução

### 1. Backend (Python/FastAPI + Dashboard)

1.  Navegue até a pasta do backend:
    ```bash
    cd backend
    ```

2.  Crie e ative o ambiente virtual:
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  Instale as dependências atualizadas:
    ```bash
    ./venv/bin/pip install -r requirements.txt
    ```
    *(Inclui agora: streamlit, plotly, easyocr, openpyxl, pandas)*

4.  **Base de Conhecimento**:
    ```bash
    ./venv/bin/python ingest.py
    ```

5.  **Rodar a API (Análise)**:
    ```bash
    ./venv/bin/python main.py
    ```
    Acesse a API em: `http://localhost:8000`

6.  **Rodar o Dashboard (Auditoria)**:
    ```bash
    ./venv/bin/streamlit run dashboard.py
    ```
    Acesse o Dashboard em: `http://localhost:8501`

### 2. Frontend (Vite/Lit)

1.  Navegue até a pasta:
    ```bash
    cd frontend
    ```
2.  Instale e rode:
    ```bash
    npm install
    npm run dev
    ```
    Acesse a UI em: `http://localhost:5173`

---

## 📁 Estrutura do Projeto

- `backend/`:
  - `main.py`: API Principal.
  - `dashboard.py`: **[NOVO]** Painel de Analytics (Streamlit).
  - `rag_engine.py`: Motor Híbrido (YOLO + OCR + RAG + Filtros).
  - `logger_setup.py`: **[NOVO]** Sistema de Logs JSON.
  - `ingest.py`: Processamento de PDFs para ChromaDB.
  - `model/`: Pesos do YOLO.
- `frontend/`: Aplicação Web (Lit/TypeScript).

## ⚠️ Nota

Esta ferramenta utiliza LLMs locais (GPT4All) e aceleração de hardware (MPS no Mac). A precisão depende da qualidade da imagem do diagrama. Sempre valide as descobertas manualmente.
