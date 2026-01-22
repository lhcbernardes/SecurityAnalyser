import cv2
import numpy as np
import os

class YOLODetector:
    def __init__(self, config_path, weights_path, classes_path):
        self.config_path = config_path
        self.weights_path = weights_path
        self.classes_path = classes_path
        self.net = None
        self.classes = []
        self.output_layers = []
        
        self._load_model()

    def _load_model(self):
        # Load classes
        if os.path.exists(self.classes_path):
            with open(self.classes_path, "r") as f:
                self.classes = [line.strip() for line in f.readlines()]
        else:
            print(f"Warning: Classes file not found at {self.classes_path}")

        # Load Weights and Config
        if os.path.exists(self.config_path) and os.path.exists(self.weights_path):
            print("Loading YOLO model...")
            self.net = cv2.dnn.readNet(self.weights_path, self.config_path)
            layer_names = self.net.getLayerNames()
            self.output_layers = [layer_names[i - 1] for i in self.net.getUnconnectedOutLayers()]
        else:
            print("Warning: Model files not found. Running in MOCK mode.")
            self.net = None

    def detect(self, image_bytes):
        """
        Runs detection on the image bytes.
        Returns list of dicts: {'class_id', 'class_name', 'confidence', 'box': [x, y, w, h]}
        """
        # Convert bytes to numpy array
        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is None:
            return []

        height, width, channels = img.shape

        if self.net:
            # Real Detection
            blob = cv2.dnn.blobFromImage(img, 0.00392, (416, 416), (0, 0, 0), True, crop=False)
            self.net.setInput(blob)
            outs = self.net.forward(self.output_layers)

            class_ids = []
            confidences = []
            boxes = []

            for out in outs:
                for detection in out:
                    scores = detection[5:]
                    class_id = np.argmax(scores)
                    confidence = scores[class_id]
                    if confidence > 0.5:
                        # Object detected
                        center_x = int(detection[0] * width)
                        center_y = int(detection[1] * height)
                        w = int(detection[2] * width)
                        h = int(detection[3] * height)

                        # Rectangle coordinates
                        x = int(center_x - w / 2)
                        y = int(center_y - h / 2)

                        boxes.append([x, y, w, h])
                        confidences.append(float(confidence))
                        class_ids.append(class_id)
            
            # Non-max suppression
            indexes = cv2.dnn.NMSBoxes(boxes, confidences, 0.5, 0.4)
            
            results = []
            for i in range(len(boxes)):
                if i in indexes:
                    x, y, w, h = boxes[i]
                    label = str(self.classes[class_ids[i]]) if class_ids[i] < len(self.classes) else "Unknown"
                    results.append({
                        "class_id": int(class_ids[i]),
                        "class_name": label,
                        "confidence": confidences[i],
                        "box": [x, y, w, h]
                    })
            return results

        else:
            # Mock Detection (for development without weights)
            # Simulating finding an 'S3 Bucket' and 'Database' to trigger rules
            # Mock Detection with Expanded Components for STRIDE Demo
            return [
                {
                    "class_id": 0,
                    "class_name": "S3 Bucket",
                    "confidence": 0.95,
                    "box": [50, 50, 100, 100]
                },
                {
                    "class_id": 1,
                    "class_name": "Database",
                    "confidence": 0.88,
                    "box": [200, 200, 100, 100]
                },
                {
                    "class_id": 2,
                    "class_name": "EC2 Instance",
                    "confidence": 0.90,
                    "box": [300, 100, 80, 80]
                },
                {
                    "class_id": 3,
                    "class_name": "Internet Gateway",
                    "confidence": 0.92,
                    "box": [400, 50, 60, 60]
                },
                {
                    "class_id": 4,
                    "class_name": "Lambda Function",
                    "confidence": 0.85,
                    "box": [150, 300, 70, 70]
                }
            ]
