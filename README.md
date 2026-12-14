<div align="center">

# 🐤 Flappy Bird

### One tiny bird. A lot of pipes. How far can you fly?

An arcade-style Flappy Bird game built with Python and Pygame. Flap through
gaps, chase your personal best, and try not to meet a pipe.

<p>
  <img src="https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white" alt="Python 3.8 or newer">
  <img src="https://img.shields.io/badge/Pygame-2.1%2B-45B649?logo=python&logoColor=white" alt="Pygame 2.1 or newer">
  <img src="https://img.shields.io/badge/Platform-Windows-lightgrey?logo=windows&logoColor=white" alt="Windows">
</p>

</div>

---

## ✨ Features

| 🕹️ Classic arcade action | 🌤️ A world that changes |
|---|---|
| Responsive flap controls with keyboard or mouse | Smooth day/night transitions every 25 points |
| Ready, pause, and game-over screens | Pipes get faster and gaps tighten as you score |
| Pause automatically when the game loses focus | Pipe gaps are bounded and placed for fairer runs |
| Bronze, silver, gold, and platinum medals | A more forgiving bird hitbox |

| 🏆 Chasing a new record | 💾 Built for repeat plays |
|---|---|
| Best score shown in the start menu | Your best score and mute setting are saved |
| Animated score count-up and a **NEW!** record badge | Corrupt save files are handled safely |
| Restart or head back to the menu after a run | Runs without a sound device |

## 🎮 Controls

| Action | Control |
|---|---|
| Flap / begin a run | `SPACE`, `↑`, or click |
| Pause / resume | `P` or `ESC` |
| Toggle sound | `M` |
| Use menus | Click a button |

## 🚀 Get started

### Requirements

- Python 3.8 or newer
- Pygame (installed from `requirements.txt`)

### Run the game

```bash
git clone https://github.com/<your-username>/<your-repository>.git
cd <your-repository>
python -m pip install -r requirements.txt
python FlappyBird.py
```

You can also launch the script from another working directory:

```powershell
python C:\path\to\FlappyBird\FlappyBird.py
```

## 🥇 Medals

| Medal | Score |
|---|---:|
| 🟤 Bronze | 10 |
| ⚪ Silver | 20 |
| 🟡 Gold | 30 |
| 💎 Platinum | 40 |

## 📦 Build for Windows

Create a standalone Windows executable with [PyInstaller](https://pyinstaller.org/):

```powershell
python -m pip install pyinstaller
pyinstaller FlappyBird.spec
```

The executable is created at `dist\FlappyBird.exe`. Game assets are bundled;
save data stays in the user's application data folder.

## 💾 Saves & logs

The game stores your high score, mute preference, and rotating debug log outside
the project folder:

- **Windows:** `%APPDATA%\FlappyBird`
- **Other platforms:** `$XDG_DATA_HOME/FlappyBird` or `~/.local/share/FlappyBird`

To use a different writable location, set `FLAPPY_BIRD_DATA_DIR` before starting
the game.

## 🗂️ Project layout

```text
FlappyBird/
├── assets/                 # Sprites, font, and sound effects
├── tests/                  # Gameplay and save-file regression tests
├── config.py               # Game and difficulty settings
├── FlappyBird.py           # Game objects, screens, and main loop
├── FlappyBird.spec         # PyInstaller build configuration
└── requirements.txt        # Python dependencies
```

## 🧪 Run tests

```bash
python -m unittest discover -s tests -v
```

---

<div align="center">

**Thanks for playing — good luck beating your high score!** 🐤

</div>
