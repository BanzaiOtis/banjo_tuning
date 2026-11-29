# Banjo Tuning Helper: notes for Claude

A personal Android app (Python + Flet 1.0) that shows every note on a 5-string banjo neck in any tuning,
with capos, transposing, scale/chord highlighting and plucked-string sounds. The owner is proficient in
Python but new to app development: explain tooling steps plainly and give exact commands.

## Environment (owner's Windows PC)
- Repo: `D:\dev\banjo_tuning` (GitHub: BanzaiOtis/banjo_tuning, public). Changes go straight to `main`.
- Python env: Anaconda, `conda activate banjo` (Python 3.12, `flet[all]`, `flet-audio`). Use Anaconda Prompt (cmd).
- Run on PC: `flet run src/main.py` · phone preview: `flet run --android src/main.py` (Flet app, same Wi-Fi)
- Build: `flet build apk` from the repo root → `build\apk\`. App ID `com.otis.banjotuning`.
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
