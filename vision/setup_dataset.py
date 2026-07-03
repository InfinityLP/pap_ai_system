import os
import json

def scaffold_dataset():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    trans_path = os.path.join(base_dir, '..', 'data', 'translations.json')
    dataset_dir = os.path.join(base_dir, '..', '..', 'datasets', 'Fruit-Images-Dataset')
    
    with open(trans_path, 'r', encoding='utf-8') as f:
        translations = json.load(f)
        
    classes = list(translations.keys())
    
    train_dir = os.path.join(dataset_dir, 'Training')
    test_dir = os.path.join(dataset_dir, 'Test')
    
    for c in classes:
        os.makedirs(os.path.join(train_dir, c), exist_ok=True)
        os.makedirs(os.path.join(test_dir, c), exist_ok=True)
        
    print(f"✅ Estructura de carpetas de dataset creada exitosamente en {os.path.abspath(dataset_dir)}")
    print(f"📷 Siguiente Paso: Añade al menos 20 imágenes por clase en 'Training' y 5 en 'Test', luego ejecuta train_transfer.py")

if __name__ == "__main__":
    scaffold_dataset()
