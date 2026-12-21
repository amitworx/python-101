"""Chapter 13.1: bugs that generics let mypy find. This file runs, but mypy reports 3 errors.

uv run mypy --strict chapters/ch13-typing/01-generics/mistakes.py
"""

from main import Stack, first, group_by

numbers: Stack[int] = Stack()
numbers.push("seven")  # error 1: a str in a Stack[int]

name: str = first([1, 2, 3])  # error 2: first() of a list[int] is an int

groups = group_by(["a", "bb"], key=len)
groups["a"]  # error 3: keys are ints here, not strs
