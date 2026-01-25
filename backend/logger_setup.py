import json
import os
from datetime import datetime

LOG_FILE = "security_audit_history.json"

def detect_provider(inventory: list) -> str:
    # Extração de segurança: suporte a strings e objetos
    items = [i.get('class_name', '') if isinstance(i, dict) else str(i) for i in inventory]
    inv_str = " ".join(items).lower()
    if 'azure' in inv_str or 'entra' in inv_str: return "Azure"
    if 'aws' in inv_str or 'rds' in inv_str: return "AWS"
    return "Multi-Cloud/Hybrid"

def log_vulnerability(inventory: list, analysis: str):
    """Persiste logs categorizados para o dashboard."""
    provider = detect_provider(inventory)
    entry = {
        "timestamp": datetime.now().isoformat(),
        "cloud_provider": provider,
        "inventory": inventory,
        "result": analysis[:1000]
    }
    
    data = []
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, "r", encoding="utf-8") as f:
            try: data = json.load(f)
            except: data = []
    
    data.append(entry)
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)