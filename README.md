# Security Analyser

Bem-vindo ao **Security Analyser**, uma ferramenta de análise de segurança automatizada para arquiteturas de sistemas. Este projeto utiliza Inteligência Artificial e **RAG (Retrieval-Augmented Generation)** para identificar componentes em diagramas de arquitetura e avaliá-los contra modelos de ameaças conhecidos (STRIDE, MITRE, OWASP) usando uma base de conhecimento contextual.

## 📋 Pré-requisitos

Certifique-se de ter instalado em sua máquina:

-   **Python 3.8+**
-   **Node.js 16+** & **npm**

## 🚀 Configuração e Execução

Siga os passos abaixo para configurar e rodar o projeto localmente.

### 1. Backend (Python/FastAPI)

O backend é responsável pela detecção de objetos via YOLO e pela análise de segurança via RAG (GPT4All + LangChain).

1.  Navegue até a pasta do backend:
    ```bash
    cd backend
    ```

2.  (Opcional, mas recomendado) Crie e ative um ambiente virtual:
    ```bash
    python3 -m venv venv
    source venv/bin/activate  # No Windows: venv\Scripts\activate
    ```

3.  Instale as dependências:
    ```bash
    ./venv/bin/pip install -r requirements.txt
    ```

4.  **Configure o RAG (Base de Conhecimento)**:
    Execute o script de ingestão para criar o banco de dados vetorial a partir dos documentos de segurança:
    ```bash
    ./venv/bin/python ingest.py
    ```

5.  Inicie o servidor:
    ```bash
    ./venv/bin/python main.py
    ```
    O backend estará rodando em `http://localhost:8000`.
    *Nota: Na primeira execução, o download do modelo LLM (aprox. 4GB) será realizado automaticamente.*

### 2. Frontend (Vite/Lit)

O frontend fornece a interface para upload do diagrama e visualização dos relatórios gerados pela IA.

1.  Abra um novo terminal e navegue até a pasta do frontend:
    ```bash
    cd frontend
    ```

2.  Instale as dependências:
    ```bash
    npm install
    ```

3.  Inicie o servidor de desenvolvimento:
    ```bash
    npm run dev
    ```
    O frontend estará acessível em `http://localhost:5173`.

---

## 🛠️ Como Usar

1.  Abra o frontend no navegador.
2.  Clique na área de upload ou arraste uma imagem (PNG/JPG) do seu diagrama de arquitetura AWS/Cloud.
3.  Aguarde o processamento (Detecção + Geração de Análise via LLM).
4.  Visualize os resultados:
    -   **Componentes Detectados**: Lista de ícones identificados.
    -   **Análise Contextual (RAG AI)**: Uma análise detalhada gerada pela IA, cobrindo riscos STRIDE, MITRE ATT&CK e OWASP Top 10 baseada no contexto do diagrama.
5.  Clique no botão **"📄 Baixar Relatório PDF"** para obter um documento formal.

## 📁 Estrutura do Projeto

- `backend/`: Código fonte da API e engine RAG.
  - `main.py`: API FastAPI e endpoints.
  - `detector.py`: Detecção de objetos com YOLOv3.
  - `rag_engine.py`: Engine de RAG usando LangChain e GPT4All.
  - `ingest.py`: Script para popular o banco vetorial (ChromaDB).
  - `report_generator.py`: Gerador de PDF.
  -   `db/`: Persistência do banco vetorial (gerado pelo ingest.py).
- `frontend/`: Código fonte da interface web (Lit/TypeScript).

---

## ⚠️ Nota

Esta ferramenta utiliza modelos de IA Generativa Local (GPT4All). A precisão da análise depende da qualidade da detecção de objetos e da base de conhecimento indexada. Sempre valide as descobertas manualmente.
