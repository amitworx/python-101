# Exercise 1.4

```bash
cd hello-project
uv add cowsay
```

`main.py`:

```python
import cowsay


def main():
    cowsay.cow("Hello!")


if __name__ == "__main__":
    main()
```

`pyproject.toml` gains a line in `dependencies`, such as `"cowsay>=6.1"`, and
`uv.lock` records the exact version installed.
