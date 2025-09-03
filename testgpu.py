import torch
import numpy
print("CUDA available:", torch.cuda.is_available())
if torch.cuda.is_available():
    print("GPU:", torch.cuda.get_device_name(0), torch.__version__)
    print("Capability:", torch.cuda.get_device_capability(0))

print("numpy:", numpy.__version__)