import os
import torch
from torch import nn, optim
from torch.utils.data import DataLoader
from torchvision import datasets, transforms, models
from tqdm import tqdm

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
DATA_DIR = "../datasets/AetherFlora-60"
BATCH_SIZE = 32
EPOCHS = 15
MODEL_PATH = "checkpoint.pth"

# ===== DATA AUGMENTATION CORRECTA =====
train_tf = transforms.Compose([
    transforms.RandomResizedCrop(224),
    transforms.RandomHorizontalFlip(),
    transforms.RandomRotation(20),
    transforms.ColorJitter(brightness=0.2, contrast=0.2),
    transforms.ToTensor(),
    transforms.Normalize([0.485,0.456,0.406],[0.229,0.224,0.225])
])

val_tf = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize([0.485,0.456,0.406],[0.229,0.224,0.225])
])

from PIL import Image

def safe_pil_loader(path):
    try:
        with open(path, 'rb') as f:
            img = Image.open(f)
            return img.convert('RGB')
    except Exception as e:
        print(f"Skipping corrupted image {path}: {e}")
        # Return a blank image
        return Image.new('RGB', (224, 224), (255, 255, 255))

train_ds = datasets.ImageFolder(os.path.join(DATA_DIR, "Training"), transform=train_tf, loader=safe_pil_loader)
val_ds = datasets.ImageFolder(os.path.join(DATA_DIR, "Test"), transform=val_tf, loader=safe_pil_loader)

train_loader = DataLoader(train_ds, batch_size=BATCH_SIZE, shuffle=True, num_workers=0)
val_loader = DataLoader(val_ds, batch_size=BATCH_SIZE, shuffle=False, num_workers=0)

# ===== MODELO =====
model = models.mobilenet_v2(weights=models.MobileNet_V2_Weights.IMAGENET1K_V1)

if os.path.exists(MODEL_PATH):
    print("Cargando conocimiento previo (checkpoint.pth) para mejorar a partir del estado actual...")
    try:
        # Load old weights (strict=False to ignore classifier size mismatch if changing classes)
        old_state = torch.load(MODEL_PATH, map_location=DEVICE, weights_only=True)
        if "model" in old_state:
            model.load_state_dict(old_state["model"], strict=False)
        else:
            model.load_state_dict(old_state, strict=False)
    except Exception as e:
        print(f"No se pudo cargar el conocimiento previo, usando pesos base: {e}")

# 🔒 Congelar TODAS las capas pre-entrenadas para acelerar masivamente en CPU
for param in model.parameters():
    param.requires_grad = False

# Reemplazar y activar solo la última capa
model.classifier[1] = nn.Linear(model.classifier[1].in_features, len(train_ds.classes))
model.to(DEVICE)

criterion = nn.CrossEntropyLoss()
optimizer = optim.Adam(model.classifier.parameters(), lr=1e-3)

# ===== EARLY STOPPING =====
patience = 3
patience_counter = 0
best_acc = 0.0

for epoch in range(EPOCHS):
    model.train()
    correct = total = 0
    train_loss = 0.0

    for imgs, labels in tqdm(train_loader, desc=f"Epoch {epoch+1}"):
        imgs, labels = imgs.to(DEVICE), labels.to(DEVICE)
        optimizer.zero_grad()
        outputs = model(imgs)
        loss = criterion(outputs, labels)
        loss.backward()
        optimizer.step()
        
        train_loss += loss.item() * imgs.size(0)
        correct += (outputs.argmax(1) == labels).sum().item()
        total += labels.size(0)

    train_acc = correct / total
    train_loss = train_loss / total

    # ===== VALIDACIÓN =====
    model.eval()
    val_correct = val_total = 0
    val_loss = 0.0
    
    with torch.no_grad():
        for imgs, labels in val_loader:
            imgs, labels = imgs.to(DEVICE), labels.to(DEVICE)
            outputs = model(imgs)
            loss = criterion(outputs, labels)
            
            val_loss += loss.item() * imgs.size(0)
            val_correct += (outputs.argmax(1) == labels).sum().item()
            val_total += labels.size(0)

    val_acc = val_correct / val_total
    val_loss = val_loss / val_total
    
    print(f"Epoch {epoch+1}: Train Loss={train_loss:.4f}, Acc={train_acc:.4f} | Val Loss={val_loss:.4f}, Acc={val_acc:.4f}")

    if val_acc > best_acc:
        best_acc = val_acc
        print(f"[*] Mejor modelo encontrado! Guardando en {MODEL_PATH}...")
        patience_counter = 0
        torch.save({
            "model": model.state_dict(),
            "classes": train_ds.classes
        }, MODEL_PATH)
    else:
        patience_counter += 1
        if patience_counter >= patience:
            print(f"⚠️ Early stopping activado tras {epoch+1} epochs sin mejora.")
            break

print("✅ Fine-tuning finalizado con precisión máxima de {:.2f}%".format(best_acc * 100))

