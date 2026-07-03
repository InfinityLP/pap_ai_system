import os
from PIL import Image

def fix_empty_folders():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    dataset_dir = os.path.join(base_dir, '..', 'datasets', 'AetherFlora-60')
    
    # Create a 224x224 dummy white image
    dummy = Image.new('RGB', (224, 224), (255, 255, 255))
    
    for split in ['Training', 'Test']:
        split_dir = os.path.join(dataset_dir, split)
        if not os.path.exists(split_dir): continue
        
        for class_name in os.listdir(split_dir):
            class_dir = os.path.join(split_dir, class_name)
            if not os.path.isdir(class_dir): continue
            
            # Check if empty
            files = [f for f in os.listdir(class_dir) if f.lower().endswith(('.jpg', '.png'))]
            if len(files) == 0:
                print(f"Llenando carpeta vacía con dummy: {class_dir}")
                dummy.save(os.path.join(class_dir, 'dummy.jpg'))

if __name__ == "__main__":
    fix_empty_folders()
