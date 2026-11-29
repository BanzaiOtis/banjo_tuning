# Banjo Tuning Helper: notes for Claude

A personal Android app (Python + Flet 1.0) that shows every note on a 5-string banjo neck in any tuning,
with capos, transposing, scale/chord highlighting and plucked-string sounds. The owner is proficient in
Python but new to app development: explain tooling steps plainly and give exact commands.

## Environment (owner's Windows PC)
- Repo: `D:\dev\banjo_tuning` (GitHub: BanzaiOtis/banjo_tuning, public). Work happens on feature branches (see Git workflow).
- Python env: Anaconda, `conda activate banjo` (Python 3.12, `flet[all]`, `flet-audio`). Use Anaconda Prompt (cmd).
- Run on PC: `flet run src/main.py` · phone preview: `flet run --android src/main.py` (Flet app, same Wi-Fi)
- Build: `python tools/build_apk.py` from the repo root → `build\apk\`. App ID `com.otis.banjotuning`.
  It prompts for the key password and runs `flet build apk` signed with the release key
  `%USERPROFILE%\keys\banjotuning-upload.jks` (alias `upload`, outside the repo), then checks the signer.
  Plain `flet build apk` signs with the debug key: don't use it for releases. Builds up to 0.3.0 were debug-signed.
- Play bundle: `python tools/build_apk.py --play` → `build\aab\banjotuning.aab`, release-signed (password).
  Google Play is the eventual goal: README "Publishing on Google Play" is the checklist; `PRIVACY.md` is
  the policy Play links to, so update it if the app ever collects data, uses the network or adds permissions.
- Dev APK: `python tools/build_apk.py --dev` → `build\apk-dev\banjotuning-dev.apk`, debug-signed, no password, app ID
  `com.otis.banjotuning.dev` named "Banjo Tuning (dev)": installs alongside the release app. Claude can run it.
  Prefer the Flet preview for everyday checks; dev APKs for things the preview can't show (e.g. sound).
- Claude's shell has no conda on PATH: run Python as `%USERPROFILE%\.conda\envs\banjo\python.exe`.
- Flutter, Android SDK and JDK were installed by Flet under `%USERPROFILE%` (`flutter\`, `Android\sdk\`, `java\`).
  Windows Developer Mode is on (needed for plugins).

## Layout
- `src/main.py` UI (all screens; state dict + `render()` redraws from it)
- `src/fretboard.py` pitch/MIDI logic, capo helpers, transposition
- `src/theory.py` scales, chords, interval names
- `src/tunings.py` default tunings · `src/tuning_store.py` custom tunings + menu visibility (tunings.json)
- `src/settings_store.py` remembered settings (settings.json) · `src/version.py` version shown in About
- `src/assets/tones/nNN.wav` one sound per MIDI note (33–109), made by `tools/make_tones.py` (44.1 kHz)
- `tests/test_*.py` plain-Python tests, no Flet needed; GitHub Actions runs them on every push

## Git workflow
- `main` must always be releasable: never commit feature or UI work directly to it.
- One short-lived branch per feature or change, made from an up-to-date `main`, named
  `feature/<name>`, `ui/<name>` or `fix/<name>` (e.g. `feature/chord-diagrams`). No long-lived `dev` branch.
- Commit freely on the branch. When it works (tests pass; checked in the Flet preview or a dev APK),
  push it and open a pull request into `main`. GitHub Actions runs the tests on the PR.
- The owner reviews and merges the PR (or tells Claude to). Abandoned ideas: just delete the branch.
- Delete the branch after merging. Tag releases on `main` (e.g. `v0.4.0`) after building them.
- Small docs-only edits (README, CLAUDE.md) may go straight to `main` if the owner says so.

## Rules
- Run every `tests/test_*.py` before committing.
- Version bumps: change `version` + `build_number` in `pyproject.toml` AND `src/version.py` (a test checks they match).
  `build_number` (Android versionCode) must always go up.
- Never commit signing keys, keystore passwords or `.env` (repo is public; `.gitignore` covers common names).
- Keep UI logic out of the logic modules so they stay testable without Flet.

## Flet 1.0 lessons learned (don't repeat these mistakes)
- `ft.run(main, assets_dir="assets")`; Dropdown uses `ft.DropdownOption(key=, text=)` and `on_select`.
- Use `ft.Alignment(0, 0)` and `ft.Padding(l, t, r, b)` (avoid older helper spellings).
- Sound: `flet_audio.Audio(src=<raw bytes>)` added to `page.services`. Pass bytes, not a file path or
  `src_base64` (doesn't exist): the phone preview can't fetch files from the PC.
- WAVs must be 44.1 kHz: 22.05 kHz files played flat on Android.
- Transpose dragging: keep ONE persistent `GestureDetector` and swap only its content's controls;
  recreating it on each redraw cancels the user's swipe.
- Flet extension controls (flet-audio) may not work in the Flet preview app the same way as in a built APK.
