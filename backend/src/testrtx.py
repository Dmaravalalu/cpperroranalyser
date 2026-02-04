import torch
print(torch.__version__)

print(torch.cuda.is_available()) # Should print True if detected
print(torch.cuda.device_count()) # Number of GPUs
print(torch.cuda.get_device_name(0)) # Name of GPU 0 (e.g., "NVIDIA GeForce RTX 3080")

x = torch.rand(5, 3)
print(x)
