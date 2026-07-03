import os
import json
import shutil
from bing_image_downloader import downloader

def build_dataset():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    trans_path = os.path.join(base_dir, '..', 'data', 'translations.json')
    dataset_dir = os.path.join(base_dir, '..', '..', 'datasets', 'Fruit-Images-Dataset')
    raw_dir = os.path.join(base_dir, 'raw_downloads')
    
    with open(trans_path, 'r', encoding='utf-8') as f:
        translations = json.load(f)
        
    classes = list(translations.keys())
    
    train_dir = os.path.join(dataset_dir, 'Training')
    test_dir = os.path.join(dataset_dir, 'Test')
    
    # Download images
    for c in classes:
        # Añadir "planta" o "fruta" a la búsqueda para más precisión
        # La mayoría de los 30 primeros son frutas, los últimos 30 plantas, pero "planta" en general ayuda
        query = f"{c} fruta" if classes.index(c) < 30 else f"{c} planta"
        print(f"Descargando imágenes para: {c} ({query})")
        
        try:
            downloader.download(query, limit=25, output_dir=raw_dir, adult_filter_off=True, force_replace=False, timeout=10, verbose=False)
            
            # Move and split
            downloaded_folder = os.path.join(raw_dir, query)
            if not os.path.exists(downloaded_folder):
                continue
                
            images = [f for f in os.listdir(downloaded_folder) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
            
            # Ensure folders exist
            os.makedirs(os.path.join(train_dir, c), exist_ok=True)
            os.makedirs(os.path.join(test_dir, c), exist_ok=True)
            
            # Split: first 20 to Train, next 5 to Test
            for i, img in enumerate(images):
                src = os.path.join(downloaded_folder, img)
                if i < 20:
                    dst = os.path.join(train_dir, c, f"{c}_{i}.jpg")
                else:
                    dst = os.path.join(test_dir, c, f"{c}_{i}.jpg")
                shutil.copy(src, dst)
        except Exception as e:
            print(f"Error descargando {c}: {e}")

if __name__ == "__main__":
    build_dataset()
    print("Dataset construido con éxito.")
