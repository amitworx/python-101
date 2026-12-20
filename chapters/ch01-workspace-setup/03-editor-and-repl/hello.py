"""Chapter 1.3: your first script.

Run it from VS Code (the Run button) or from a terminal:
    uv run chapters/ch01-workspace-setup/03-editor-and-repl/hello.py

To keep exploring after it finishes, open the REPL with the script loaded:
    uv run python -i chapters/ch01-workspace-setup/03-editor-and-repl/hello.py
Then try typing:  area(3, 4)
"""


def area(width: float, height: float) -> float:
    """Area of a rectangle."""
    return width * height


print("Hello, Python!")
print("2 + 3 =", 2 + 3)
print("A 3 by 4 room has an area of", area(3, 4))
