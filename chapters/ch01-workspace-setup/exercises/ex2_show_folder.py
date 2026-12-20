"""Exercise 1.2: print the folder you are running from."""

from pathlib import Path

print(f"Current folder : {Path.cwd()}")
