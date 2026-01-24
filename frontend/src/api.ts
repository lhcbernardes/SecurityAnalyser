export interface Detection {
  class_id: number;
  class_name: string;
  confidence: number;
  box: [number, number, number, number];
}

export interface AnalysisResult {
  filename: string;
  detections: Detection[];
  flaws: string[];
  stride_report: Record<string, string[]>;
  mitre_report: Record<string, string[]>;
  owasp_report: Record<string, string[]>;
  rag_analysis?: string;
  image_path?: string;
}

export async function uploadImage(file: File): Promise<AnalysisResult> {
  const formData = new FormData();
  formData.append('file', file);

  const response = await fetch('http://localhost:8000/analyze', {
    method: 'POST',
    body: formData,
  });

  if (!response.ok) {
    throw new Error(`Server responded with ${response.status}`);
  }

  return response.json();
}
