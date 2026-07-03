import os

def check_files(data_dir):
    for root, _, files in os.walk(data_dir):
        for file in files:
            path = os.path.join(root, file)
            # Check 0 byte files
            if os.path.getsize(path) == 0:
                print(f"Borrando archivo vacío: {path}")
                os.remove(path)
                continue
                
            # Check for Windows Invalid Argument errors explicitly
            try:
                with open(path, 'rb') as f:
                    f.read(1)
            except Exception as e:
                print(f"Error abriendo {path}: {e}")
                try:
                    os.remove(path)
                except:
                    pass

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    dataset_dir = os.path.join(base_dir, '..', '..', 'datasets', 'Fruit-Images-Dataset')
    check_files(os.path.join(dataset_dir, 'Training'))
    check_files(os.path.join(dataset_dir, 'Test'))
