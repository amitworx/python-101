# Python 101: the video lessons

The code from the YouTube series **Python Tutorial for Beginners** on [Skillz Home](https://www.youtube.com/@skillzhome), which follows the book Python 101 by Amit Sharma. Each video has its own folder.

You need [VS Code](https://code.visualstudio.com) and [Docker Desktop](https://www.docker.com).

1. Download this repository ([ZIP](https://github.com/amitworx/python-101/archive/refs/heads/main.zip)) and unpack it.
2. Open the `videos` folder in VS Code.
3. Start the box with Python and JupyterLab. The first time takes a few minutes:

   ```
   docker compose up -d
   ```

4. Run a program:

   ```
   docker compose exec lab python lesson01/my_days.py
   ```

5. Open the notebooks at http://localhost:8888
6. Stop the box when you're finished. Your files stay on your computer:

   ```
   docker compose down
   ```

| Video | Folder | Chapter in the book |
|---|---|---|
| 1. Your first Python program | [lesson01](lesson01) | [1: Setting up a modern workspace](../chapters/ch01-workspace-setup) |
| 2. Numbers, and why 0.1 + 0.2 looks wrong | [lesson02](lesson02) | [2: Values, variables and types](../chapters/ch02-values-and-types) |
