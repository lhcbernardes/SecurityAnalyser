from typing import List, Dict

def analyze_flaws(detections: List[Dict]) -> List[str]:
    """
    Analyzes list of detected objects and returns a list of potential security flaws.
    
    Args:
        detections: List of dictionaries, each containing:
                    {'class_id': int, 'class_name': str, 'confidence': float, 'box': [x, y, w, h]}
    
    Returns:
        List of strings describing the flaws.
    """
    flaws = []
    
    # Extract just the class names for easier checking
    detected_classes = [d['class_name'] for d in detections]
    
    # 1. Check for Public S3 Buckets (simplistic rule: if 'S3' exists but no 'WAF' or 'Firewall')
    has_s3 = any('s3' in c.lower() for c in detected_classes)
    has_protection = any(p in detected_classes for p in ['WAF', 'Firewall', 'Security Group'])
    
    if has_s3 and not has_protection:
        flaws.append("Possível Bucket S3 Público: S3 detectado sem WAF ou Firewall visível.")

    # 2. Check for Database exposure (Database without Private Subnet/Security Group)
    has_db = any('database' in c.lower() or 'rds' in c.lower() for c in detected_classes)
    if has_db and not has_protection:
         flaws.append("Risco de Exposição de Banco de Dados: Banco de dados detectado sem Security Group ou Firewall explícito.")

    # 3. HTTP usage (if 'HTTP' text or icon is detected instead of 'HTTPS')
    if 'HTTP' in detected_classes:
        flaws.append("Protocolo Inseguro: Uso de HTTP detectado. Recomenda-se atualizar para HTTPS.")

    # If no flaws found but objects were detected, return a generic safe message or empty list
    # For now, let's return a default if the list is empty to ensure frontend sees something
    if not flaws and detections:
        flaws.append("Nenhuma falha arquitetural óbvia detectada com base nos componentes visíveis.")
        
    return flaws

def analyze_stride(detections: List[Dict]) -> Dict[str, List[str]]:
    """
    Performs a STRIDE analysis based on detected components.
    STRIDE: Spoofing, Tampering, Repudiation, Information Disclosure, Denial of Service, Elevation of Privilege
    """
    stride_report = {
        "Spoofing (Falsificação)": [],
        "Tampering (Violação)": [],
        "Repudiation (Repúdio)": [],
        "Information Disclosure (Divulgação de Informação)": [],
        "Denial of Service (Negação de Serviço)": [],
        "Elevation of Privilege (Elevação de Privilégio)": []
    }
    
    detected_classes = [d['class_name'] for d in detections]
    detected_classes_lower = [c.lower() for c in detected_classes]
    
    # S - Spoofing
    # Entry points without authentication
    if any(c in detected_classes_lower for c in ['internet gateway', 'api gateway', 'load balancer']):
        if not any(c in detected_classes_lower for c in ['cognito', 'auth', 'waf']):
            stride_report["Spoofing (Falsificação)"].append("Ponto de entrada público detectado sem serviço de Autenticação visível.")
            
    # T - Tampering
    # Lack of integrity checks or encryption in transit
    if 'http' in detected_classes:
        stride_report["Tampering (Violação)"].append("Protocolo HTTP não criptografado detectado; dados em trânsito podem ser alterados.")
    if 'database' in detected_classes_lower and not 'kms' in detected_classes_lower:
         stride_report["Tampering (Violação)"].append("Banco de dados detectado sem integração visível com KMS/Criptografia.")

    # R - Repudiation
    # Lack of logging
    if not any(c in detected_classes_lower for c in ['cloudtrail', 'cloudwatch', 'logging']):
        stride_report["Repudiation (Repúdio)"].append("Nenhum serviço de log (CloudTrail/CloudWatch) detectado. Ações podem ser irrastreáveis.")

    # I - Information Disclosure
    # Data bleeding/exposure
    if 's3 bucket' in detected_classes_lower:
        if not 'waf' in detected_classes_lower:
             stride_report["Information Disclosure (Divulgação de Informação)"].append("Bucket S3 com potencial acesso público sem proteção WAF.")
    if 'database' in detected_classes_lower:
         stride_report["Information Disclosure (Divulgação de Informação)"].append("Banco de dados potencialmente exposto se não estiver em sub-rede privada.")

    # D - Denial of Service
    # Single points of failure, lack of scaling
    if 'ec2 instance' in detected_classes_lower and not 'load balancer' in detected_classes_lower:
        stride_report["Denial of Service (Negação de Serviço)"].append("Instância EC2 detectada sem Load Balancer; potencial ponto único de falha.")
    if 'lambda function' in detected_classes_lower and not 'api gateway' in detected_classes_lower:
        stride_report["Denial of Service (Negação de Serviço)"].append("Lambda exposta diretamente; considere usar API Gateway para controle de tráfego.")

    # E - Elevation of Privilege
    # weak access controls
    if 'internet gateway' in detected_classes_lower and 'database' in detected_classes_lower:
        stride_report["Elevation of Privilege (Elevação de Privilégio)"].append("Potencial caminho direto do Internet Gateway para o Banco de Dados.")

    return {k: list(set(v)) for k, v in stride_report.items()}

def analyze_mitre(detections: List[Dict]) -> Dict[str, List[str]]:
    """
    Performs a MITRE ATT&CK analysis based on detected components.
    """
    mitre_report = {
        "Initial Access (Acesso Inicial)": [],
        "Execution (Execução)": [],
        "Persistence (Persistência)": [],
        "Privilege Escalation (Escalação de Privilégio)": [],
        "Defense Evasion (Evasão de Defesa)": [],
        "Credential Access (Acesso a Credenciais)": [],
        "Discovery (Descoberta)": [],
        "Lateral Movement (Movimentação Lateral)": [],
        "Collection (Coleta)": [],
        "Exfiltration (Exfiltração)": [],
        "Impact (Impacto)": []
    }
    
    detected_classes = [d['class_name'] for d in detections]
    detected_classes_lower = [c.lower() for c in detected_classes]
    
    # T1190 - Exploit Public-Facing Application
    if any(c in detected_classes_lower for c in ['internet gateway', 'load balancer']) and not 'waf' in detected_classes_lower:
        mitre_report["Initial Access (Acesso Inicial)"].append("T1190: Componentes voltados para o público (Gateway/LB) detectados sem WAF. Vulnerável a exploração.")

    # T1078 - Valid Accounts
    if 'cognito' in detected_classes_lower or 'auth' in detected_classes_lower:
        # This is actually a good thing, but worth noting in context of what attackers might target
        pass 
    elif any(c in detected_classes_lower for c in ['api gateway', 'management console']):
         mitre_report["Initial Access (Acesso Inicial)"].append("T1078: Potencial para credenciais padrão/fracas em interfaces expostas.")

    # T1557 - Man-in-the-Middle
    if 'http' in detected_classes:
         mitre_report["Credential Access (Acesso a Credenciais)"].append("T1557: Tráfego HTTP não criptografado permite sniffing de credenciais/ataques MitM.")

    # T1046 - Network Service Discovery
    if 'vpc peering' in detected_classes_lower:
         mitre_report["Discovery (Descoberta)"].append("T1046: VPC Peering detectado - garanta que as tabelas de rotas restrinjam varreduras/descobertas desnecessárias.")

    # T1537 - Transfer Data to Cloud Account
    if 's3 bucket' in detected_classes_lower and not 'private link' in detected_classes_lower:
        mitre_report["Exfiltration (Exfiltração)"].append("T1537: Bucket S3 usado sem PrivateLink/VPC Endpoint - potencial para exfiltração de dados pela internet pública.")

    # T1496 - Resource Hijacking
    if 'ec2 instance' in detected_classes_lower and not 'cloudwatch' in detected_classes_lower:
         mitre_report["Impact (Impacto)"].append("T1496: Instâncias EC2 sem monitoramento (CloudWatch) são alvos principais para cryptojacking.")

    return {k: list(set(v)) for k, v in mitre_report.items()}

def analyze_owasp(detections: List[Dict]) -> Dict[str, List[str]]:
    """
    Performs an OWASP Top 10 analysis based on detected components.
    """
    owasp_report = {
        "A01:2021-Broken Access Control (Quebra de Controle de Acesso)": [],
        "A02:2021-Cryptographic Failures (Falhas Criptográficas)": [],
        "A03:2021-Injection (Injeção)": [],
        "A04:2021-Insecure Design (Design Inseguro)": [],
        "A05:2021-Security Misconfiguration (Configuração Insegura)": [],
        "A06:2021-Vulnerable and Outdated Components (Componentes Vulneráveis e Desatualizados)": [],
        "A07:2021-Identification and Authentication Failures (Falhas de Identificação e Autenticação)": [],
        "A08:2021-Software and Data Integrity Failures (Falhas de Integridade de Software e Dados)": [],
        "A09:2021-Security Logging and Monitoring Failures (Falhas de Log e Monitoramento de Segurança)": [],
        "A10:2021-Server-Side Request Forgery (SSRF)": []
    }
    
    detected_classes = [d['class_name'] for d in detections]
    detected_classes_lower = [c.lower() for c in detected_classes]

    # A01 - Broken Access Control
    if 's3 bucket' in detected_classes_lower and not 'iam' in detected_classes_lower:
        owasp_report["A01:2021-Broken Access Control (Quebra de Controle de Acesso)"].append("Bucket S3 detectado sem controles IAM explícitos visíveis.")

    # A02 - Cryptographic Failures
    if 'http' in detected_classes:
        owasp_report["A02:2021-Cryptographic Failures (Falhas Criptográficas)"].append("Uso de HTTP (Texto Simples) representa grave risco à confidencialidade dos dados.")
    if 'database' in detected_classes_lower and not 'kms' in detected_classes_lower:
        owasp_report["A02:2021-Cryptographic Failures (Falhas Criptográficas)"].append("Banco de dados detectado sem Criptografia em Repouso (KMS).")

    # A03 - Injection
    if 'database' in detected_classes_lower and 'api gateway' in detected_classes_lower and not 'waf' in detected_classes_lower:
        owasp_report["A03:2021-Injection (Injeção)"].append("Banco de dados conectado via API Gateway sem WAF - alto risco de Injeção de SQL.")

    # A05 - Security Misconfiguration
    if 'internet gateway' in detected_classes_lower and 'database' in detected_classes_lower:
         owasp_report["A05:2021-Security Misconfiguration (Configuração Insegura)"].append("Banco de dados potencialmente alcançável via Internet Gateway - Verifique Security Groups.")

    # A07 - Identification and Authentication Failures
    if any(c in detected_classes_lower for c in ['api gateway']) and not any(c in detected_classes_lower for c in ['cognito', 'auth']):
        owasp_report["A07:2021-Identification and Authentication Failures (Falhas de Identificação e Autenticação)"].append("API Gateway detectado sem Provedor de Autenticação (Cognito/Auth0).")

    # A09 - Security Logging and Monitoring Failures
    if not any(c in detected_classes_lower for c in ['cloudtrail', 'cloudwatch']):
        owasp_report["A09:2021-Security Logging and Monitoring Failures (Falhas de Log e Monitoramento de Segurança)"].append("Falta crítica de lógica de Log/Monitoramento (CloudTrail/CloudWatch).")

    return {k: list(set(v)) for k, v in owasp_report.items()}
