# THE UNANSWERED · Project instructions

These instructions apply to `C:\Users\Pares\Desktop\THE-UNANSWERED` and its subdirectories. This is Md Pares Mahmud's university Software Technology final project (student ID 2023521460120).

## Project ownership and GitHub

- **Project title** · THE UNANSWERED
- **Project owner and developer** · Md Pares Mahmud
- **GitHub username** · [Pares-mh](https://github.com/Pares-mh)
- For authorized commits, use the owner's configured Git identity and write professional, descriptive commit messages.
- Do not list ChatGPT, OpenAI, Sol, Astra, Codex, or any other AI tool as a project author, team member, or co-author. Omit unnecessary AI-generated signatures and promotional references from source code, README files, game credits, and commit messages.
- Keep public-facing documentation clean and professional. Preserve required third-party asset credits, dependency licenses, and any mandatory AI-use disclosures.
- Keep private development conversations, personal photographs, and confidential story documents such as `STORY_BIBLE.md` out of the public repository. Review other documentation for confidential story material before publication.
- Obtain the owner's approval before publishing the repository or changing its visibility.

## Start every development session here

1. Read this file, [DEVELOPMENT_STATUS.md](DEVELOPMENT_STATUS.md), and [GAME_DESIGN.md](GAME_DESIGN.md) before modifying code. Read the relevant project documentation and inspect the affected source, data, and tests.
2. Treat [STORY_BIBLE.md](STORY_BIBLE.md) as the canonical narrative source. Read it before touching dialogue, story progression, characters, endings, or narrative assets. Changes to the storyline or character identities require the owner's explicit approval.
3. Continue from the latest verified state. Use [ARCHITECTURE.md](ARCHITECTURE.md) for code and data boundaries, [ASSET_MANIFEST.md](ASSET_MANIFEST.md) for asset contracts and provenance, [CHANGELOG.md](CHANGELOG.md) for the change history, and [README.md](README.md) for commands.

## Session handoff

- Resume from `phase-8a-verified` on `main`. The prologue, Chapters I–VII, all four endings, and credits are implemented. Phase 8A integration commit `b127903` passed 37 automated tests. [Development status](DEVELOPMENT_STATUS.md#phase-8a-session-handoff)
- Phase 8B is the next task, subject to the owner's authorization at the next session. Use the approved character direction, exact sprite grids, and isolated preview before integrating original art. Reference photos were provided in a separate ChatGPT conversation. Confirm access privately and keep originals outside the tracked repository. [Character art handoff](DEVELOPMENT_STATUS.md#phase-8b-character-art-handoff)

## Objectives and constraints

- Deliver an original, playable 2D top-down psychological mystery for the university demonstration. The campaign targets 30–45 minutes, seven chapters after the prologue, and four meaningful endings. Follow the current phase and the scope requested by the owner.
- Use Python and Pygame Zero as the primary stack on Windows PC. Use Pygame for the rendering, collision, audio, or input primitives that need it. The verified local setup uses Python 3.13.9, Pygame Zero 1.2.1, and Pygame 2.6.1 in this project's `.venv`.
- Target 1280 × 720 at 60 FPS. Keep runtime fully offline and single-player. Use deterministic evidence validation. External AI APIs, online services, and LLM inference are outside scope.
- Keep story and map content in the existing data format where it fits, retain delta-time movement and resource caching, and keep the architecture small. Use the central font loader and bundled fonts with Pygame's default fallback. System-font enumeration, registry changes, and edits to installed Pygame files are prohibited.
- Derive objectives, hints, and deduction explanations from the active location, collected evidence, and completed steps. Preserve reveal order. Story Mode and Detective Mode may vary guidance only. Both must use the same evidence, validation, and progression requirements, and switching modes must preserve campaign progress.
- Keep personal reference photographs private and outside distributable builds unless the owner explicitly approves inclusion. Track source and licensing information for distributable assets.

## Development and handoff

- Preserve existing working functionality and entry points while extending the project. Reuse the current architecture and avoid unnecessary rebuilds.
- Work only inside this workspace. Unrelated projects and files outside this workspace are off-limits for modification. Obtain explicit approval before deleting important existing files.
- Test every significant implementation. Run the relevant tests and syntax checks after major changes. Use the existing `.venv` for the regression suite and launch `main.py` to exercise the changed flow on Windows when available. Record the actual environment, scope, and result. Record any graphical or manual checks that could not be run.
- Distinguish implemented behavior, verified results, planned work, and untested behavior. Keep important decisions in the relevant project files so work can resume independently of conversation history.
- Update [DEVELOPMENT_STATUS.md](DEVELOPMENT_STATUS.md) after every development session and update both it and [CHANGELOG.md](CHANGELOG.md) after every meaningful change. Before ending the session, record unresolved bugs or verification gaps, the latest verification date, and one exact next development task.
- Keep conversational responses concise to conserve model usage.
