# PyTorch tensors (Chapter 20.5)

PyTorch is not one of the repository's default dependencies, because it is large. Install it first:

```bash
uv pip install torch                                                     # Windows, macOS
uv pip install torch --index-url https://download.pytorch.org/whl/cpu   # Linux without an NVIDIA GPU
```

The tests in this folder are skipped when PyTorch isn't installed. They were run with PyTorch 2.16 on Python 3.15 (CPU).
