# test_inference.py
# Autor: Gilberto Alejandro Otaño González
# Descrição: Teste de inferência local do modelo treinado

import torch
from torchvision import models, transforms
from PIL import Image

MODEL_PATH = "checkpoint.pth"
IMAGE_PATH = "datasets/Fruit-Images-Dataset/Test/Apple Red 1/0_100.jpg"
NUM_CLASSES = 131

device = "cuda" if torch.cuda.is_available() else "cpu"
model = models.mobilenet_v2()
model.classifier[1] = torch.nn.Linear(model.last_channel, NUM_CLASSES)
checkpoint = torch.load(MODEL_PATH)
model.load_state_dict(checkpoint["model_state"])
model.eval().to(device)

transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize([0.485,0.456,0.406],[0.229,0.224,0.225])
])

img = Image.open(IMAGE_PATH)
x = transform(img).unsqueeze(0).to(device)

with torch.no_grad():
    y = model(x)
    pred = torch.argmax(y, dim=1).item()

print("Classe prevista:", pred)
