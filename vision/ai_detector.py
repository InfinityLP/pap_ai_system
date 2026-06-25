import torch
from PIL import Image
from transformers import pipeline
import threading
import logging

# We use a lightweight open-source model from Hugging Face for AI image detection
# Model: dima806/ai-generated-image-detection
# It returns labels like "Real" or "Fake" / "AI"

_detector_pipeline = None
_detector_lock = threading.Lock()

def get_detector():
    global _detector_pipeline
    with _detector_lock:
        if _detector_pipeline is None:
            try:
                device = 0 if torch.cuda.is_available() else -1
                _detector_pipeline = pipeline("image-classification", model="dima806/ai-generated-image-detection", device=device)
            except Exception as e:
                logging.error(f"Error loading AI detector: {e}")
                return None
        return _detector_pipeline

def detect_ai_image(image_path: str) -> float:
    """
    Returns a probability (0.0 to 1.0) of the image being AI-generated.
    Returns -1.0 if there is an error.
    """
    pipe = get_detector()
    if pipe is None:
        return -1.0
        
    try:
        image = Image.open(image_path).convert("RGB")
        results = pipe(image)
        # Results format: [{'label': 'AI', 'score': 0.98}, {'label': 'Real', 'score': 0.02}]
        # We look for the label that indicates AI generation
        ai_score = 0.0
        for res in results:
            label = res['label'].lower()
            if 'ai' in label or 'fake' in label:
                ai_score = res['score']
                return float(ai_score)
            
            # If the model only returns 'real' and we didn't find 'ai', we invert the real score
            if 'real' in label:
                ai_score = 1.0 - res['score']
                
        return float(ai_score)
    except Exception as e:
        logging.error(f"Error during AI detection: {e}")
        return -1.0
