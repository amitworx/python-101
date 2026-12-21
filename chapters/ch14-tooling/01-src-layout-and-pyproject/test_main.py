from main import PROJECT, read_pyproject, summary, tree


def test_src_layout():
    lines = tree(PROJECT)
    assert "├── src" in lines
    assert any(line.endswith("py.typed") for line in lines)
    assert not any("__pycache__" in line for line in lines)


def test_pyproject():
    config = read_pyproject(PROJECT)
    assert config["project"]["scripts"] == {"todo": "py101_todo.cli:main"}
    assert summary(config)[0] == "name:            py101-todo 1.0.0"


def test_tree_drawing(tmp_path):
    (tmp_path / "pkg").mkdir()
    (tmp_path / "pkg" / "a.py").touch()
    (tmp_path / "README.md").touch()
    assert tree(tmp_path) == ["├── pkg", "│   └── a.py", "└── README.md"]
