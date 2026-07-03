"""
AetherFlora AI - Vision Module v4.0
YOLOv8 Nano for detection + EfficientNet_B0 for high-precision classification.
Handles multiple fruits and exotic classes locally.
"""
import torch
import os
import cv2
import numpy as np
import threading
import logging
from torchvision import transforms, models
from PIL import Image
from core.system_state import SYSTEM_STATE, BASE_DIR

try:
    from ultralytics import YOLO
except ImportError:
    YOLO = None

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

# Constantes de Detección Visual (HSV y Umbrales)
CONFIDENCE_THRESHOLD_YOLO = 0.6
CONFIDENCE_THRESHOLD_CROP = 0.3
IMG_TARGET_SIZE = (224, 224)

# Rangos HSV
HSV_RED_MIN_1 = np.array([0, 60, 60])
HSV_RED_MAX_1 = np.array([10, 255, 255])
HSV_RED_MIN_2 = np.array([160, 60, 60])
HSV_RED_MAX_2 = np.array([180, 255, 255])
HSV_ORANGE_MIN = np.array([10, 100, 100])
HSV_ORANGE_MAX = np.array([25, 255, 255])
HSV_YELLOW_MIN = np.array([20, 80, 100])
HSV_YELLOW_MAX = np.array([35, 255, 255])
HSV_WHITE_MIN = np.array([0, 0, 150])
HSV_WHITE_MAX = np.array([180, 60, 255])


# For generic classification fallback
transform = transforms.Compose(
    [
        transforms.Resize(IMG_TARGET_SIZE),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
    ]
)

LABEL_NORMALIZE = {
    "granny smith": "apple",
    "banana": "banana",
    "pineapple": "pineapple",
    "strawberry": "strawberry",
    "orange": "orange",
    "lemon": "lemon",
    "fig": "fig",
    "pomegranate": "pomegranate",
    "cucumber": "cucumber",
    "bell pepper": "bell pepper",
    "tomato": "tomato",
    "mango": "mango",
    "pear": "pear",
    "plum": "plum",
    "grape": "grape",
    "watermelon": "watermelon",
    "peach": "peach",
    "acorn squash": "squash",
    "butternut squash": "squash",
    "zucchini": "zucchini",
}

import json

_LOCALES = {}
try:
    with open(os.path.join(BASE_DIR, "data", "locales.json"), "r", encoding="utf-8") as f:
        _LOCALES = json.load(f)
except Exception as e:
    logging.error(f"Error loading locales: {e}")

def _dominant_color_is_red(image: Image.Image) -> bool:
    try:
        img = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        mask1 = cv2.inRange(hsv, HSV_RED_MIN_1, HSV_RED_MAX_1)
        mask2 = cv2.inRange(hsv, HSV_RED_MIN_2, HSV_RED_MAX_2)
        red_pixels = cv2.countNonZero(mask1) + cv2.countNonZero(mask2)
        total = img.shape[0] * img.shape[1]
        return (red_pixels / total) > 0.08
    except Exception as e:
        logging.warning(f"Error checking red color: {e}")
        return False

def verify_fruit_color(clean_key: str, image: Image.Image) -> float:
    """Validador Croma-Estructural: Penaliza multiplicando si el color no cuadra con la fruta predicha."""
    try:
        img = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        total = img.shape[0] * img.shape[1]
        
        if clean_key == "orange":
            mask = cv2.inRange(hsv, HSV_ORANGE_MIN, HSV_ORANGE_MAX)
            ratio = cv2.countNonZero(mask) / total
            if ratio < 0.05:
                return 0.2  # Penalización drástica si no hay naranja
        elif clean_key == "strawberry":
            mask1 = cv2.inRange(hsv, HSV_RED_MIN_1, HSV_RED_MAX_1)
            mask2 = cv2.inRange(hsv, HSV_RED_MIN_2, HSV_RED_MAX_2)
            ratio = (cv2.countNonZero(mask1) + cv2.countNonZero(mask2)) / total
            if ratio < 0.05:
                return 0.3
        elif clean_key == "banana":
            mask = cv2.inRange(hsv, HSV_YELLOW_MIN, HSV_YELLOW_MAX)
            ratio = cv2.countNonZero(mask) / total
            if ratio < 0.05:
                return 0.5
        elif "apple" in clean_key:
            # Interior de manzana picada (blanco/amarillo claro)
            mask_white = cv2.inRange(hsv, HSV_WHITE_MIN, HSV_WHITE_MAX)
            ratio = cv2.countNonZero(mask_white) / total
            if ratio > 0.2:
                return 1.3 # Bonificación si es una manzana picada (mucho blanco)
                
        return 1.0 # Multiplicador neutral
    except Exception as e:
        logging.warning(f"Error in verify_fruit_color: {e}")
        return 1.0

from deep_translator import GoogleTranslator

_TRANSLATION_CACHE = {}

def _translate(clean_key: str, lang: str) -> str:
    target_lang = 'pt' if lang == "PT" else 'es'
    cache_key = f"{clean_key}_{target_lang}"
    
    if cache_key in _TRANSLATION_CACHE:
        return _TRANSLATION_CACHE[cache_key]
        
    table = _LOCALES.get(lang, {})
    if clean_key in table:
        _TRANSLATION_CACHE[cache_key] = table[clean_key]
        return table[clean_key]
        
    try:
        translated = GoogleTranslator(source='auto', target=target_lang).translate(clean_key)
        res = translated.title()
        _TRANSLATION_CACHE[cache_key] = res
        return res
    except Exception:
        return clean_key.title()

# Global YOLO instance
_yolo_model = None
# Global EfficientNet instance
_efficient_model = None
_efficient_classes = None

_model_lock = threading.Lock()

def load_model():
    """Carga los modelos en memoria de forma segura (Thread-Safe)."""
    global _yolo_model, _efficient_model, _efficient_classes
    with _model_lock:
        if YOLO and _yolo_model is None:
            try:
                _yolo_model = YOLO(os.path.join(BASE_DIR, "yolov8n.pt"))
            except Exception as e:
                logging.error(f"Error loading YOLO: {e}")

        if _efficient_model is None:
            ckpt_path = os.path.join(BASE_DIR, "vision", "checkpoint.pth")
            if os.path.exists(ckpt_path):
                try:
                    import torch.nn as nn
                    ckpt = torch.load(ckpt_path, map_location=DEVICE)
                    model = models.mobilenet_v2(weights=None)
                    num_ftrs = model.classifier[1].in_features
                    num_classes = len(ckpt["classes"])
                    model.classifier[1] = nn.Linear(num_ftrs, num_classes)
                    model.load_state_dict(ckpt["model"])
                    model.to(DEVICE)
                    model.eval()
                    _efficient_model = model
                    _efficient_classes = ckpt["classes"]
                    logging.info("Loaded custom checkpoint.pth successfully.")
                except Exception as e:
                    logging.error(f"Failed to load custom checkpoint.pth: {e}")
            
            if _efficient_model is None:
                logging.info("Falling back to default EfficientNet")
                weights = models.EfficientNet_B0_Weights.IMAGENET1K_V1
                model = models.efficientnet_b0(weights=weights)
                model.to(DEVICE)
                model.eval()
                _efficient_model = model
                _efficient_classes = weights.meta["categories"]
            
        return _efficient_model, _efficient_classes

def _classify_crop(model, classes, crop_img: Image.Image):
    tensor = transform(crop_img).unsqueeze(0).to(DEVICE)
    with torch.no_grad():
        outputs = model(tensor)
        probs = torch.softmax(outputs, dim=1)[0]
    
    top3 = torch.topk(probs, 3)
    for idx, score in zip(top3.indices, top3.values):
        raw = str(classes[idx]).lower().replace("_", " ")
        clean_key = raw
        for pattern, norm in LABEL_NORMALIZE.items():
            if pattern in raw:
                clean_key = norm
                break
        if clean_key == "apple":
            clean_key = "apple (red)" if _dominant_color_is_red(crop_img) else "apple (green)"
        
        # If it's a known fruit or high confidence, return it
        adjusted_score = float(score) * verify_fruit_color(clean_key, crop_img)
        if clean_key in _LOCALES.get("PT", {}) or adjusted_score > 0.4:
            return clean_key, min(adjusted_score, 1.0)
    
    # Fallback to top 1
    idx = top3.indices[0]
    raw = str(classes[idx]).lower().replace("_", " ")
    return raw, float(top3.values[0])

def predict_image(model: torch.nn.Module, classes: list, image_path: str) -> list[tuple[str, float]]:
    """
    Analiza una imagen utilizando YOLO para detección y EfficientNet para clasificación.
    Evita doble lectura de disco convirtiendo el formato PIL a CV2 en memoria.
    """
    image = Image.open(image_path).convert("RGB")
    lang = SYSTEM_STATE.get("language", "PT")
    
    results_map = {}
    
    # 1. Try YOLO detection if available
    if _yolo_model is not None:
        try:
            cv_img = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            yolo_results = _yolo_model(cv_img, verbose=False)[0]
            
            for box in yolo_results.boxes:
                cls_id = int(box.cls[0])
                conf = float(box.conf[0])
                name = yolo_results.names[cls_id].lower()
                
                # If YOLO is very confident and it's a known class we care about (apple, banana, orange)
                if conf > 0.6 and name in LABEL_NORMALIZE.values():
                    clean_name = name
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    crop = image.crop((x1, y1, x2, y2))
                    
                    if clean_name == "apple":
                        clean_name = "apple (red)" if _dominant_color_is_red(crop) else "apple (green)"
                    
                    color_mult = verify_fruit_color(clean_name.split(" (")[0], crop)
                    adjusted_conf = conf * color_mult
                    
                    if clean_name not in results_map or results_map[clean_name] < adjusted_conf:
                        results_map[clean_name] = adjusted_conf
                
                # If YOLO found something generic (like "bowl" or "dining table" ignore it for crop)
                elif conf > 0.3 and name not in ['bowl', 'dining table', 'person']:
                    # Crop and pass to EfficientNet
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    crop = image.crop((x1, y1, x2, y2))
                    clean_name, score = _classify_crop(model, classes, crop)
                    
                    if clean_name not in results_map or results_map[clean_name] < score:
                        results_map[clean_name] = score
        except Exception as e:
            pass

    # 2. If YOLO found nothing or no YOLO, use full image with EfficientNet
    if not results_map:
        tensor = transform(image).unsqueeze(0).to(DEVICE)
        with torch.no_grad():
            outputs = model(tensor)
            probs = torch.softmax(outputs, dim=1)[0]
        
        top10 = torch.topk(probs, 10)
        merged = {}
        for idx, score in zip(top10.indices, top10.values):
            raw = str(classes[idx]).lower().replace("_", " ")
            clean_key = raw
            for pattern, norm in LABEL_NORMALIZE.items():
                if pattern in raw:
                    clean_key = norm
                    break
            if clean_key == "apple":
                clean_key = "apple (red)" if _dominant_color_is_red(image) else "apple (green)"
            
            adjusted_score = float(score) * verify_fruit_color(clean_key.split(" (")[0], image)
            
            if clean_key not in merged:
                merged[clean_key] = adjusted_score
            else:
                merged[clean_key] += adjusted_score
        
        top3_full = sorted(merged.items(), key=lambda x: x[1], reverse=True)[:3]
        for clean_key, score in top3_full:
            results_map[clean_key] = min(score, 1.0)

    # Format output
    final_results = []
    # Sort by score descending
    sorted_items = sorted(results_map.items(), key=lambda x: x[1], reverse=True)[:3]
    for clean_key, score in sorted_items:
        translated = _translate(clean_key, lang)
        final_results.append((translated, min(score, 1.0)))
        
    return final_results if final_results else [("Desconhecido" if lang=="PT" else "Desconocido", 0.0)]

