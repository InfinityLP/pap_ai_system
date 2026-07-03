import os
import json
import shutil

def isolate_dataset():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    trans_path = os.path.join(base_dir, '..', 'data', 'translations.json')
    raw_dir = os.path.join(base_dir, 'raw_downloads')
    new_dataset_dir = os.path.join(base_dir, '..', '..', 'datasets', 'AetherFlora-60')
    
    with open(trans_path, 'r', encoding='utf-8') as f:
        translations = json.load(f)
        
    classes = list(translations.keys())
    
    train_dir = os.path.join(new_dataset_dir, 'Training')
    test_dir = os.path.join(new_dataset_dir, 'Test')
    
    # Create isolated dataset
    for c in classes:
        query = f"{c} fruta" if classes.index(c) < 30 else f"{c} planta"
        downloaded_folder = os.path.join(raw_dir, query)
        
        if not os.path.exists(downloaded_folder):
            continue
            
        images = [f for f in os.listdir(downloaded_folder) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))]
        
        os.makedirs(os.path.join(train_dir, c), exist_ok=True)
        os.makedirs(os.path.join(test_dir, c), exist_ok=True)
        
        for i, img in enumerate(images):
            src = os.path.join(downloaded_folder, img)
            dst_folder = train_dir if i < 20 else test_dir
            dst = os.path.join(dst_folder, c, f"{c}_{i}.jpg")
            shutil.copy(src, dst)
            
    print("Dataset de 60 clases aislado y creado con éxito.")

if __name__ == "__main__":
    isolate_dataset()
