# Security Analyser

Bem-vindo ao **Security Analyser**, uma ferramenta de análise de segurança automatizada para arquiteturas de sistemas. Este projeto utiliza Inteligência Artificial para identificar componentes em diagramas de arquitetura e avaliá-los contra modelos de ameaças conhecidos, como **STRIDE**, **MITRE ATT&CK** e **OWASP Top 10**.

## 📋 Pré-requisitos

Certifique-se de ter instalado em sua máquina:

-   **Python 3.8+**
-   **Node.js 16+** & **npm**

## 🚀 Configuração e Execução

Siga os passos abaixo para configurar e rodar o projeto localmente.

### 1. Backend (Python/FastAPI)

O backend é responsável pelo processamento da imagem, detecção de objetos e lógica de análise de segurança.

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
    pip install -r requirements.txt
    ```

4.  Inicie o servidor:
    ```bash
    uvicorn main:app --reload
    ```
    O backend estará rodando em `http://localhost:8000`.

### 2. Frontend (Vite/Lit)

O frontend fornece a interface para upload do diagrama e visualização dos relatórios.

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
    O frontend estará acessível (geralmente) em `http://localhost:5173`.

---

## 🛠️ Como Usar

1.  Abra o frontend no navegador.
2.  Clique na área de upload ou arraste uma imagem (PNG/JPG) do seu diagrama de arquitetura AWS/Cloud.
3.  Aguarde o processamento.
4.  Visualize os resultados na tela:
    -   **Componentes Detectados**: Lista de ícones identificados (e.g., S3, EC2, WAF).
    -   **Avaliação de Segurança**: Falhas diretas baseadas na combinação de componentes.
    -   **Relatórios Detalhados**: Seções expansíveis para STRIDE, MITRE e OWASP.
5.  Clique no botão **"📄 Baixar Relatório PDF"** para obter um documento formal com todos os achados.

## 📁 Estrutura do Projeto

-   `backend/`: Código fonte da API e lógica de IA.
    -   `main.py`: Ponto de entrada da API.
    -   `detector.py`: Wrapper para o modelo YOLO.
    -   `logic.py`: Regras de análise (STRIDE, MITRE, OWASP).
    -   `report_generator.py`: Gerador de PDF.
-   `frontend/`: Código fonte da interface web.
    -   `src/analysis-app.ts`: Componente principal da aplicação.

---

## ⚠️ Nota

Esta ferramenta utiliza modelos de detecção de objetos que podem não ser 100% precisos. Sempre valide as descobertas manualmente.
