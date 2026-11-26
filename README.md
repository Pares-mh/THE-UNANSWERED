# THE UNANSWERED

**Not every answer is the truth.**

A top-down psychological mystery by Md Pares Mahmud (2023521460120). Phase 1 is the playable apartment prologue and a three-claim Truth Board.

## Launch on Windows

Open a PowerShell terminal in the project root and run:

```powershell
.\.venv\Scripts\python.exe main.py
```

The project environment is already set up in this workspace. For a fresh copy, use Python 3.13 and run:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

The game runs offline after setup. The window is 1280 × 720.

## Environment and dependencies

The verified Windows setup uses Python 3.13.9, Pygame Zero 1.2.1, Pygame 2.6.1, and SDL 2.28.4. [requirements.txt](requirements.txt) pins the two direct Python dependencies. Pip installs NumPy through Pygame Zero. The project includes its runtime game assets, fonts, and font license notices, so setup is the only step that may need downloads.

## Controls

| Input | Action |
| --- | --- |
| WASD or arrow keys | Move |
| E | Interact with the nearby object or pet Lula |
| Enter | Continue dialogue, select a menu option, or check a claim |
| J | Open or close the journal |
| Tab | Open or close the Truth Board after the unknown message |
| Esc | Close an overlay or pause and resume |
| Mouse or Up/Down | Select a menu option |
| Truth Board arrows | Up/Down selects the claim. Left/Right selects the evidence. |
| Truth Board 1, 2, 3 | Choose Verified, Contradicted, or Insufficient Evidence |

Read the phone on the coffee table, examine the laptop and Echo's photograph, then return to the phone. Pet Lula whenever he is nearby.

## Project layout

- `main.py` provides the Pygame Zero hooks. `game/` handles the session, apartment, visuals, UI, and story rules.
- `data/apartment.json` stores the room layout, collision footprints, and Lula's route. `data/prologue.json` stores dialogue, evidence, and claim rules.
- `images/rs.png` and `images/lula.png` are replaceable sprite sheets. Sprite columns are idle, walk A, and walk B. Rs uses 24 × 33 px cells with rows facing down, left, right, and up. Lula uses 28 × 18 px cells with rows facing left and right.
- `tools/build_assets.py` builds the shipped placeholder sheets, icon, and sounds. Run `python -m tools.build_assets` from the project environment to regenerate the placeholders. The generator overwrites the corresponding assets, so keep replacement artwork separately before running it.

## Testing

Run these commands from the project root in PowerShell:

```powershell
.\.venv\Scripts\python.exe -m compileall -q main.py settings.py game tools tests
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

For a native smoke check, launch `main.py` using the command above. Confirm the main menu renders and New Game opens the apartment and shows the opening dialogue. The automated tests use SDL dummy video and audio by default. See [DEVELOPMENT_STATUS.md](DEVELOPMENT_STATUS.md) for the recorded results.

## Project handoff

Start with the development status and project instructions. The architecture notes cover code and data flow, the asset manifest lists formats and credits, and the changelog records development history. [Development status](DEVELOPMENT_STATUS.md) · [Project instructions](AGENTS.md) · [Architecture](ARCHITECTURE.md) · [Asset manifest](ASSET_MANIFEST.md) · [Changelog](CHANGELOG.md)

The owner keeps `GAME_DESIGN.md` and `STORY_BIBLE.md` in the local workspace. Both contain campaign spoilers.
