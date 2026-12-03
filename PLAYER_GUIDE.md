# THE UNANSWERED

*Not every answer is the truth.*

Original game by Md Pares Mahmud · Software Technology final project.

## Install and play

Extract the full Windows x64 ZIP. Open the extracted folder and run **THE UNANSWERED.exe**. Keep the `_internal` folder beside the executable. The game runs offline at 1280 × 720 and includes its Python runtime.

Select **New Game** to start or **Continue** to resume. Closing the window normally, choosing **Exit**, or returning to the main menu from Pause saves your location and completed progress. You can resume an in-progress conversation. If you quit partway through a puzzle, reopen it when you return. Your progress, difficulty, audio preferences and ending unlocks are stored in `%LOCALAPPDATA%\THE UNANSWERED\`. To move an older source build's progress, copy its `.saves` folder beside the executable before the first launch. The game imports campaign and preference files only where the destination does not already exist.

## Controls

| Input | Action |
| --- | --- |
| WASD or arrows | Move |
| E | Interact when the prompt appears |
| Enter | Read the next line, open a highlighted menu item, or check an answer |
| J / O / H | Journal / objective checklist / hint |
| Tab | Truth Board after it unlocks |
| F5 | Save while exploring or paused, between dialogues |
| Esc | Close the active panel or pause |
| Mouse | Select menu and puzzle controls |
| F11 or Alt+Enter | Switch between windowed and borderless fullscreen. You can switch apps while the game stays open. |

Story Mode adds a gold marker and optional route dots. On the Truth Board, **Find evidence [R]** selects the relevant collected record, and you choose the verdict. Detective Mode uses the same puzzles and endings with lighter guidance. Ask for **More help** if you get stuck. Change difficulty from the title or pause menu. **Explain** provides feedback, and **Hint** asks for confirmation before showing an exact answer.

Collect evidence through exploration and dialogue. Compare records and choose only what they establish. After finishing your current playthrough, the **Endings** menu can replay discovered outcomes. Ending unlocks carry over between campaigns.

An optional local file named `beautiful_lie.mp3`, `beautiful_lie.ogg`, or `beautiful_lie.wav` in `%LOCALAPPDATA%\THE UNANSWERED\soundtrack\` provides a one-time title-screen excerpt, a quiet cue when you sit with Echo in Chapter VII, and the full score for The Beautiful Lie and its credits. The original score resumes after each excerpt.

Edit `excerpts.json` in that same folder to customize the two cues. Times and durations are in seconds. The volume is a multiplier from 0 to 1 alongside the game's Master and Music sliders. A cue with zero volume or duration uses the normal score. Restart the game after changing the file.

```json
{
  "menu_excerpt": {"start": 12.4, "duration": 21.8, "volume": 0.58},
  "reunion_excerpt": {"start": 2.0, "duration": 9.5, "volume": 0.32}
}
```
