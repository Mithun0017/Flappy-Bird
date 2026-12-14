<div align="center">

# 🐤 Flappy Bird

### One tiny bird. A lot of pipes. How far can you fly?

An arcade-style Flappy Bird game built with **Python** and **Pygame**.
Flap through the gaps, chase your personal best, and try not to meet a pipe.

<p>
  <img src="https://img.shields.io/badge/Python-3.8%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/Pygame-2.1%2B-45B649?style=for-the-badge&logo=python&logoColor=white" alt="Pygame 2.1+">
  <img src="https://img.shields.io/badge/Platform-Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white" alt="Windows">
</p>

</div>

---

## 📸 Screenshots

<div align="center">

| Start Menu | Gameplay | Game Over |
|:---:|:---:|:---:|
| <img src="screenshots/1.png" alt="Start menu" width="250"> | <img src="screenshots/2.png" alt="Gameplay" width="250"> | <img src="screenshots/3.png" alt="Game over screen" width="250"> |

</div>

---

## 🎮 Controls

| Action | Control |
|:---|:---|
| 🐦 Flap / begin a run | <kbd>SPACE</kbd> · <kbd>↑</kbd> · **Click** |
| ⏸️ Pause / resume | <kbd>P</kbd> · <kbd>ESC</kbd> |
| 🔇 Toggle sound | <kbd>M</kbd> |
| 🖱️ Menus | **Click** a button |

---

## 🚀 Get Started

### Requirements

- **Python 3.8** or newer
- **Pygame** (installed from `requirements.txt`)

### Run the game

```bash
git clone https://github.com/Mithun0017/Flappy-Bird.git
cd Flappy-Bird
python -m pip install -r requirements.txt
python FlappyBird.py
```

---

## 📦 Build for Windows

Create a standalone executable with [PyInstaller](https://pyinstaller.org/):

```powershell
python -m pip install pyinstaller
pyinstaller FlappyBird.spec
```

The executable is created at `dist\FlappyBird.exe`. Game assets are bundled,
and save data stays in the user's application data folder.

---

## 💾 Saves & Logs

Your high score, mute preference, and a rotating debug log are stored outside
the project folder:

| Platform | Location |
|:---|:---|
| **Windows** | `%APPDATA%\FlappyBird` |
| **Other** | `$XDG_DATA_HOME/FlappyBird` or `~/.local/share/FlappyBird` |

Want a different location? Set `FLAPPY_BIRD_DATA_DIR` before starting the game.

---

## 🗂️ Project Layout

```text
Flappy-Bird/
├── assets/            # Sprites, font, and sound effects
├── tests/             # Gameplay and save-file regression tests
├── config.py          # Game and difficulty settings
├── FlappyBird.py      # Game objects, screens, and main loop
├── FlappyBird.spec    # PyInstaller build configuration
└── requirements.txt   # Python dependencies
```

---

## 🧪 Run Tests

```bash
python -m unittest discover -s tests -v
```

---

## 👨‍💻 Author

<div align="center">

**Mithun**

<a href="https://github.com/Mithun0017"><img src="https://img.shields.io/badge/GitHub-Mithun0017-181717?style=for-the-badge&logo=github&logoColor=white" alt="GitHub"></a>
<a href="https://www.linkedin.com/in/Mithun0017"><img src="https://img.shields.io/badge/LinkedIn-Mithun0017-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn"></a>
<a href="https://x.com/mithun1710"><img src="https://img.shields.io/badge/X-@mithun1710-000000?style=for-the-badge&logo=x&logoColor=white" alt="X"></a>
<a href="mailto:mithun200617@gmail.com"><img src="https://img.shields.io/badge/Email-Contact-EA4335?style=for-the-badge&logo=gmail&logoColor=white" alt="Email"></a>

</div>

---

<div align="center">

**Thanks for playing. Good luck beating your high score!** 🐤

Made with ❤️ and Python

</div>
