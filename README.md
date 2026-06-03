# MnemonicMancer 🧿
### *Flip. Match. Remember. Conquer the grid.*

---

A terminal-based memory card game that runs entirely in your console — no browser, no GUI, just pure Unicode sorcery. Flip beautifully crafted ASCII glyph-portraits of mythical creatures to find matching pairs, climb the leaderboard, and replay your best runs as a lightning-fast animation.

---

## ✨ Features

- 🃏 **Generative Glyph-Portraits** — Every card face is a hand-crafted Unicode block-art character: Ravens, Phoenixes, Wraiths, Hydras, and 11 more mythic entities
- 📐 **Scalable Difficulty** — Choose your grid size and let the chaos scale with it; more pairs means more pain
- 🏆 **Persistent Leaderboard** — Your best flip-counts per grid size are saved to `leaderboard.json` and displayed between rounds
- ⏪ **Replay System** — After every game, watch your entire move history replayed as a smooth fast-forward animation
- ⌨️ **Vim-Style Navigation** — Move with arrow keys *or* `h j k l` like a true terminal wizard
- 🎴 **Flip Animations** — Cards animate through a half-open state before revealing their face, making every flip feel satisfying
- 🖥️ **Pure Terminal UI** — Powered by `blessed` for clean, flicker-free rendering across any modern terminal emulator

---

## 🚀 Installation & Running

> **Requirements:** Python 3.9+

```bash
# 1. Clone the repository
git clone https://github.com/sami-23/MnemonicMancer.git
cd MnemonicMancer

# 2. (Recommended) Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate        # macOS / Linux
# .venv\Scripts\activate         # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Launch the game
python main.py
```

### Controls

| Key | Action |
|-----|--------|
| `↑ ↓ ← →` or `h j k l` | Move cursor |
| `Enter` or `Space` | Flip selected card |
| `q` | Quit to menu |

---

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| [**blessed**](https://pypi.org/project/blessed/) | Terminal rendering, input handling & ANSI control |
| **dataclasses** | Clean, typed game-state and card models |
| **json** | Leaderboard persistence across sessions |
| **random** | Card shuffling and grid generation |
| **time** | Flip animations and replay frame timing |

---

## 📸 Screenshot

![Screenshot](screenshot.png)

---

## 🙌 Credits

Built by **Sami Malik** using **Claude** (Anthropic) + **GPT-4o** (OpenAI) via [Project Factory](https://github.com/sami-23)