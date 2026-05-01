# NFSU2 Tool

A small Windows desktop tool that edits the game credits value stored in a **Need For Speed: Underground 2** save file.

> ⚠️ **You are modifying your save files at your own risk.**

Game credits are stored at offset `0xA16A` of the save file as a signed 32-bit little-endian integer
(range: `0` – `2,147,483,647`). The app always creates a timestamped `.backup` copy of the
original save before writing.

---

## Easiest way to run it (no Python knowledge required)

1. Make sure **Python 3.10 or newer** is installed. If not, get it from <https://www.python.org/downloads/>
   and during the installer **tick "Add python.exe to PATH"**.
2. Double-click **`run.bat`** in this folder.

The first run will:

- create a virtual environment in `.venv\`
- install PySide6 from `requirements.txt`
- launch the GUI

Every later run just launches the GUI.

---

## Using the GUI

1. Click **Browse...** and pick your NFSU2 save file.
   - The save file usually lives in `%LOCALAPPDATA%\NFS Underground 2\`
   - Save files have **no file extension** — the dialog uses `*.*` so they still show up.
2. The current game credits value is displayed automatically.
3. Type the new game credits amount (0 – 2,147,483,647).
4. Click **Backup & Save**.
   - A copy of your original save is created next to it as `<savename>.<timestamp>.backup`.
   - Only the 4 bytes at offset `0xA16A` are modified.

---

## Manual install (developers)

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

## Files in this project

| File              | Purpose                                                         |
| ----------------- | --------------------------------------------------------------- |
| `main.py`         | The PySide6 GUI app                                             |
| `requirements.txt`| Python dependencies (`PySide6`)                                 |
| `run.bat`         | One-click setup + launcher for non-Python users                 |
| `README.md`       | This file                                                       |
| `README.txt`      | Plain-text version of this guide                                |
| `LICENSE`         | MIT license text                                                |
| `.gitignore`      | Ignores `.venv/`, `__pycache__/`, `*.backup`                    |

## Safety notes

- The tool only reads/writes the 4 bytes at offset `0xA16A` of the save file you select.
- It never touches anything else on your system, makes no network calls, and runs no shell commands.
- A timestamped backup is always created before writing, so you can roll back by deleting the
  modified save and renaming the `.backup` file.

## License

Released under the [MIT License](LICENSE).
