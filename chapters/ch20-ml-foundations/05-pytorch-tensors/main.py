"""Chapter 20.5: PyTorch tensors, autograd, and a training loop, on the CPU.

PyTorch is large, so it isn't installed with the book's other packages. Install it with:
    uv pip install torch
(on Linux, add  --index-url https://download.pytorch.org/whl/cpu  for the much smaller CPU-only build)

Run it:
    uv run chapters/ch20-ml-foundations/05-pytorch-tensors/main.py
"""

import torch
from torch import nn

TEMPS = [12, 14, 15, 17, 18, 20, 21, 23, 24, 26]
CUPS = [182, 175, 170, 160, 158, 147, 140, 133, 128, 117]


def tensor_basics() -> None:
    t = torch.tensor([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]])
    print(t.shape, t.dtype, t.device)
    print(t.sum(dim=0), t.mean().item(), (t @ t.T).tolist())
    print(torch.from_numpy(t.numpy() * 10).int())  # NumPy and PyTorch convert freely


def autograd_demo() -> float:
    """PyTorch works out gradients for you: the calculus from 20.2, automatically."""
    w = torch.tensor(2.0, requires_grad=True)
    loss = (w * 3 - 12) ** 2  # at w=2: (6 - 12)^2 = 36
    loss.backward()  # d loss / d w = 2 * (3w - 12) * 3 = -36
    print(f"loss {loss.item():.0f}, gradient {w.grad.item():.0f}")  # type: ignore[union-attr]
    return float(w.grad)  # type: ignore[arg-type]


def train_line(epochs: int = 300, lr: float = 0.1) -> tuple[float, float, float]:
    """The tea-stall line again, with PyTorch's building blocks."""
    torch.manual_seed(0)
    # shape (10, 1): 10 rows, 1 feature
    x = torch.tensor(TEMPS, dtype=torch.float32).unsqueeze(1)
    y = torch.tensor(CUPS, dtype=torch.float32).unsqueeze(1)
    mean, std = x.mean(), x.std(correction=0)
    xs = (x - mean) / std

    model = nn.Linear(in_features=1, out_features=1)  # y = w*x + b
    loss_fn = nn.MSELoss()
    optimiser = torch.optim.SGD(model.parameters(), lr=lr)

    for _ in range(epochs):
        optimiser.zero_grad()  # 1. clear old gradients
        loss = loss_fn(model(xs), y)  # 2. forward: predict and measure
        loss.backward()  # 3. backward: compute gradients
        optimiser.step()  # 4. update the parameters

    w_s, b_s = model.weight.item(), model.bias.item()
    return w_s / std.item(), b_s - w_s * mean.item() / std.item(), loss.item()


def train_xor(epochs: int = 2_000) -> list[int]:
    """A problem no straight line can solve: a small neural network learns it."""
    torch.manual_seed(1)
    X = torch.tensor([[0.0, 0.0], [0.0, 1.0], [1.0, 0.0], [1.0, 1.0]])
    y = torch.tensor([[0.0], [1.0], [1.0], [0.0]])
    model = nn.Sequential(nn.Linear(2, 8), nn.ReLU(), nn.Linear(8, 1))
    optimiser = torch.optim.Adam(model.parameters(), lr=0.05)
    loss_fn = nn.BCEWithLogitsLoss()
    for _ in range(epochs):
        optimiser.zero_grad()
        loss = loss_fn(model(X), y)
        loss.backward()
        optimiser.step()
    with torch.no_grad():  # no gradients needed for predictions
        return (torch.sigmoid(model(X)) > 0.5).int().flatten().tolist()


def main() -> None:
    tensor_basics()
    autograd_demo()
    w, b, loss = train_line()
    print(f"nn.Linear learnt w={w:+.2f}, b={b:.1f}, loss {loss:.2f}")
    print("XOR predictions for 00, 01, 10, 11:", train_xor())
    print(
        "parameters in the XOR network:",
        sum(
            p.numel()
            for p in nn.Sequential(
                nn.Linear(2, 8), nn.ReLU(), nn.Linear(8, 1)
            ).parameters()
        ),
    )


if __name__ == "__main__":
    main()
