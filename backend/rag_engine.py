import os
import json
from dotenv import load_dotenv

load_dotenv()

from typing import List, Dict
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.llms import GPT4All
from langchain_chroma import Chroma
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate

class RAGEngine:
    def __init__(self):
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.db_dir = os.path.join(self.base_dir, "db")
        self.models_dir = os.path.join(self.base_dir, "models")
        os.makedirs(self.models_dir, exist_ok=True)
        
        # Local Embeddings
        print("Loading Local Embeddings (all-MiniLM-L6-v2)...")
        self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        self.vector_store = Chroma(persist_directory=self.db_dir, embedding_function=self.embeddings)
        self.retriever = self.vector_store.as_retriever(search_kwargs={"k": 5})
        
        # Local LLM (GPT4All)
        # Using a model that is balanced (often "mistral-7b-openorca.Q4_0.gguf" or "snoozy")
        # GPT4All will auto-download if not present
        print("Loading Local LLM (GPT4All)...")
        self.llm = GPT4All(
            model="mistral-7b-openorca.Q4_0.gguf", # This is a good default for RAG
            # path=self.models_dir # Optional: customize download path
        )
        
        # Define a prompt for security analysis
        template = """
        Use the following pieces of context to analyze the security architecture described in the question.
        The input is a list of detected components in a system architecture diagram.
        
        Context: {context}
        
        Question: {question}
        
        Provide a comprehensive security analysis. You MUST structure your response using the full STRIDE model and other frameworks as follows:

        ### 1. STRIDE Analysis (Mandatory: Cover ALL 6 categories)
        *   **Spoofing:** Identify risks of impersonation (e.g., weak authentication, pre-signed URLs).
        *   **Tampering:** Risks of code/data modification (e.g., Code injection, IaC tampering).
        *   **Repudiation:** CRITICAL - Analyze availability of logs (CloudTrail, CloudWatch). Can an attacker delete logs?
        *   **Information Disclosure:** Check for data leaks (Public S3 Buckets, unencrypted EBS, Internet Gateway exposure).
        *   **Denial of Service (DoS):** Resource exhaustion risks (Lambda, API Gateway, auto-scaling abuse).
        *   **Elevation of Privilege:** IAM Role risks, potential Container Escapes (if EKS/ECS is implied), or over-privileged policies.

        ### 2. MITRE ATT&CK & OWASP
        *   Map identified risks to specific MITRE tactics (e.g., T1078 Valid Accounts, T1485 Data Destruction).
        *   Mention relevant OWASP Top 10 categories (e.g., A05:2021 Security Misconfiguration).

        ### 3. Critical Recommendations
        *   Provide specific AWS-focused remediation steps (e.g., "Enable MFA", "Restrict Security Groups").

        Format the output as a clear, structured markdown response.
        """
        self.prompt = PromptTemplate(
            template=template, 
            input_variables=["context", "question"]
        )
        
        self.qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=self.retriever,
            chain_type_kwargs={"prompt": self.prompt}
        )

    def analyze(self, detections: List[Dict]) -> str:
        # 1. Convert detections to a descriptive string query
        component_counts = {}
        for d in detections:
            name = d['class_name']
            component_counts[name] = component_counts.get(name, 0) + 1
            
        description = ", ".join([f"{count}x {name}" for name, count in component_counts.items()])
        query = f"Analyze the security risks for a system with the following components: {description}."
        
        try:
            print(f"RAG Query: {query}")
            result = self.qa_chain.invoke({"query": query})
            return result.get("result", "No analysis generated.")
        except Exception as e:
            print(f"RAG Error: {e}")
            return f"Error during RAG analysis: {str(e)}"
