# Project Delta — Indtech Resistance (Pixel JRPG)

A retro 16-bit style Turn-Based JRPG built from scratch using **Python** and **Pygame-CE**, designed to demonstrate clean Object-Oriented Programming (OOP), Finite State Machine (FSM) architecture, and Data-Driven Game Design.

## World & Premise
Set in the post-tech ruins of **Indtech**, a once-advanced technological nation conquered by the cosmic regime **Wowox**, players take the role of **Delta-01**, a resistance fighter carrying the indomitable spirit (*Tekad Baja*) of Indtech's fallen heroes. Explore ruined sectors, scavenge legacy tech gear, and defeat Wowox patrols (**Bazer**, **Terwok**, and **Commander Lickers**).

## Technical Highlights (Software Engineering)
* **Finite State Machine (FSM):** Decoupled game states (`TitleState`, `OverworldState`, `BattleState`) managed through a central loop in `main.py` for clean state transitions without global spaghetti code.
* **Data-Driven Design:** Enemy stats, AI tiers, items, and NPC dialogues are externalized into structured JSON files (`data/*.json`), separating game content from engine logic.
* **Frame-Rate Independent Physics & AABB Collision:** Movement is normalized and multiplied by delta-time (`dt`), with separate X/Y axis bounding-box resolution to prevent corner snagging.
* **Virtual Pixel Scaling:** Renders natively on a `320x240` pixel buffer and integer-scales 3x (`960x720`) without anti-aliasing blur.
* **State Serialization (Save/Load):** Persists player stats, equipment, inventory, and world flags into JSON save files.

## Controls
* **Move / Navigate Menu:** `W A S D` or `Arrow Keys`
* **Interact / Confirm / Advance Text:** `Z`, `Space`, or `Enter`
* **Field Status & Save Menu:** `ESC` or `Tab`

## Installation & Setup

```bash
# 1. Clone repository
git clone [https://github.com/YuizakiOnodera/project-delta.git](https://github.com/YuizakiOnodera/project-delta.git)
cd project-delta

# 2. Create and activate virtual environment
python -m venv venv
# Windows:
.\venv\Scripts\Activate.ps1
# Linux/macOS:
source venv/bin/activate

# 3. Install dependencies & run
pip install -r requirements.txt
python main.py
