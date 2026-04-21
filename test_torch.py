import torch
print("torch version:", torch.__version__)
print("CUDA available:", torch.cuda.is_available())
if torch.cuda.is_available():
    print("Device name:", torch.cuda.get_device_name(0))
    print("CUDA device count:", torch.cuda.device_count())
    # memória (pode não funcionar em todas as versões)
    print("Current device index:", torch.cuda.current_device())