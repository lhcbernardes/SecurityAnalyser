
import sys
import os
import json

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

try:
    from rag_engine import RAGEngine
    
    # Mock detections
    detections = [
        {'class_name': 'S3 Bucket', 'class_id': 0, 'confidence': 0.9, 'box': []},
        {'class_name': 'EC2 Instance', 'class_id': 1, 'confidence': 0.9, 'box': []},
        {'class_name': 'Internet Gateway', 'class_id': 2, 'confidence': 0.9, 'box': []}
    ]
    
    print("Initializing RAG Engine...")
    rag = RAGEngine()
    
    print("Running Analysis...")
    result = rag.analyze(detections)
    
    print("\n--- RAG Analysis Result ---")
    print(result)
    print("---------------------------\n")

    # Basic verification checks
    if "OWASP" in result or "well-architected" in result.lower() or "least privilege" in result.lower():
         print("SUCCESS: RAG output contains references to knowledge base concepts.")
    else:
         print("WARNING: RAG output might be generic. Check content above.")

except Exception as e:
    import traceback
    traceback.print_exc()
    print(f"FAILED: {e}")
    sys.exit(1)
