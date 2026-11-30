# Banjo Tuning Helper

Shows the name of every note on a 5-string banjo neck (open to fret 25) for the tuning you pick.
Tap notes to highlight them everywhere they appear, light up a scale or chord, and hear any note
at its real pitch.

## Project layout

```
banjo_tuning/
  pyproject.toml        project settings (used later to build the Android app)
  src/
    main.py             the screens: settings, fretboard (vertical or sideways), Manage tunings, About
    fretboard.py        the music logic (note names, which note is at which fret)
    theory.py           scales, chords and interval names
    tunings.py          the built-in (default) tunings
    tuning_store.py     saves/loads your custom tunings and which tunings show in the menu
    settings_store.py   remembers your settings between launches
    version.py          version shown on the About screen (must match pyproject.toml)
    assets/tones/       one short plucked-string sound per pitch (n48.wav = MIDI note 48 = C3)
  tools/
    make_tones.py       regenerates the sound files; tweak its settings to change the sound
    build_apk.py        builds the APK signed with your release key (see "Signing key");
                        --play for the Google Play bundle (.aab), --dev for a test copy
  tests/                checks for the logic modules (GitHub runs them on every push)
  PRIVACY.md            the privacy policy (Google Play links to it)
  .github/workflows/    the GitHub "Tests" job
```

## One-time setup (Anaconda Prompt)

Open **Anaconda Prompt** from the Start menu and run:

```
conda create -n banjo python=3.12 -y
conda activate banjo
pip install "flet[all]" flet-audio
```

The environment lives in your Anaconda folder, not in Google Drive, which is what you want.
Google Drive would try to sync thousands of library files.

## Getting the latest changes

Changes are committed to GitHub (github.com/BanzaiOtis/banjo_tuning). Before running or building,
open **GitHub Desktop** and click **Fetch origin**, then **Pull origin**. If you edit files yourself,
commit and push them before asking for more changes, so the two copies don't conflict.

## Every time you work on it

```
conda activate banjo
cd /d D:\dev\banjo_tuning
flet run src/main.py
```

A phone-shaped window opens. Leave it open: **saving a change to a .py file reloads the app automatically.**

To preview on your phone instead, run `flet run --android src/main.py` and scan the QR code with the
Flet app (phone and PC on the same Wi-Fi).

To try a real APK on your phone (e.g. for sound, which can behave differently in the Flet app),
build a **dev copy**: `python tools/build_apk.py --dev` (no password; output: `build\apk-dev\banjotuning-dev.apk`).
It's a separate app called "Banjo Tuning (dev)" that installs **alongside** the real one,
so you can reinstall or uninstall it freely. It has its own saved tunings and settings.

Check the logic: run any file in `tests/`, e.g. `python tests/test_fretboard.py`.
GitHub also runs all of them after every push: see the ✓ / ✗ next to each commit, or the **Actions** tab.

## How the 5th string is shown

The short 5th string usually begins at the 5th fret (you can change this in the app), so its cells below that fret are blank.
Its open note appears in the row for the fret where it starts, and it goes up a semitone per fret from there,
matching how banjo tab numbers the 5th string.

## Sound

- **Tap a string name** (above the neck, or left of it when sideways) to hear that open string,
  and tap **♪** to strum all five. Handy for tuning by ear. These work whether or not note sounds are on.
- Turn on **Play notes when tapped** to hear each note you tap, at the pitch it really sounds on the banjo
  (Open G is g4 D3 G3 B3 D4; a retuned string uses the nearest pitch with its new note name,
  so Drop C's 4th string is C3).
- **Play on: Long-press** makes a normal tap only highlight; press and hold to hear the note.
- **Ring length** (Short / Medium / Full) and **volume** are in the Sound section of the settings.

Sound needs the `flet-audio` package. Without it the sound options are greyed out.

## Highlighting

- **Tap notes** to highlight them everywhere on the neck, each in its own colour (good for building a chord shape).
  Tap again to remove one, or ✕ in the top bar to clear them all.
- **Highlight: Scale / Chord** with a **Root** lights up every note of, say, G Mixolydian or D7:
  the root in red, the other notes in gold.
- **Show: Intervals from root** replaces note names with their role relative to the root (1, ♭3, 5, ♭7...).

## Other settings

- **Neck: Sideways** lays the neck horizontally with the 1st string on top, like tab; scroll left and right.
  Best with the phone turned to landscape.
- Your settings are remembered between launches (in `settings.json` next to `tunings.json`).
- **About** (bottom of the settings) shows the version and build number.

## Capo and custom tunings

- **Capo** (in the settings panel): the capo shows as a silver bar across the 4th-1st strings.
  Notes behind it are greyed out (and can't be tapped), and the string headings show the notes the open strings now sound.
  The 5th string has its own **5th string capo** setting, which works the same way.
- **Manage tunings** (button in the settings panel): tick which tunings appear in the menu
  (or use Select all / Deselect all),
  and add, edit or delete your own. They're saved on the device in `tunings.json` in the app's data folder
  (on your PC during `flet run`: `src/.flet/storage/data/`).

## Transpose

Turn on **Transpose mode** in the settings panel, then drag the fretboard up or down: each fret's worth
of drag moves every string up or down a semitone, keeping the intervals (or use the − / + buttons).
The bar shows the shift and the resulting tuning; ⟲ resets it and 💾 saves it as a custom tuning.

To retune a single string, tap its button in the row under the bar (**5th**, **4th**, **3rd**, **2nd**, **1st**):
drags and − / + then move only that string, and its name is highlighted at the top of the neck. Tap **All** to
move every string together again. Each string's button shows how far that string now is from the original
tuning (e.g. **3rd +3**); strings moved differently from the rest are coloured so they stand out.
With **All** picked, ⟲ undoes everything; with a string picked, it undoes just that string's own moves.

While the mode is on, dragging transposes instead of scrolling; turn it off to scroll again
(the transposition stays applied).

## Releasing a new version

Each release has two numbers in `pyproject.toml`:

- `version` (e.g. 0.2.0) is what users see. Raise the **patch** (0.2.**1**) for fixes,
  the **minor** (0.**3**.0) for new features, and the **major** (**1**.0.0) for the first Play Store release.
- `build_number` is Android's internal version code. Add 1 every release, and never reuse or lower it.

Steps:
1. Bump both numbers in `pyproject.toml` **and** `src/version.py` (the About screen reads that one;
   the tests fail if they don't match), commit and push (or ask Claude to).
2. Pull in GitHub Desktop, then build the signed APK: `python tools/build_apk.py`
   (it asks for the signing key's password; see **Signing key** below).
   Don't use plain `flet build apk` for releases: it silently signs with Android's debug key.
3. Install and test the APK on your phone.
4. On GitHub: **Releases → Draft a new release**, create tag `vX.Y.Z` on `main`, describe the changes,
   attach the APK (renamed e.g. `banjo_tuning-0.2.0.apk`), and publish.

## Signing key

Android only installs an update over the app if both are signed with the **same key**.
Lose the key (or its password) and every phone has to uninstall the app (losing saved tunings and settings)
before it can install a new version. So the key is created once and backed up.

- The key file is `%USERPROFILE%\keys\banjotuning-upload.jks`, deliberately **outside the repo**
  (the repo is public; `.gitignore` also blocks `*.jks` as a safety net).
  To keep it elsewhere, set the `FLET_ANDROID_SIGNING_KEY_STORE` environment variable to its full path.
- Its alias is `upload`. The password is never saved anywhere: `tools/build_apk.py` asks for it each build.
- **Back up both** the `.jks` file (cloud drive, USB stick) and the password (a password manager).

Creating the key (one time only), in Anaconda Prompt:

```
mkdir "%USERPROFILE%\keys"
"%USERPROFILE%\java\17.0.13+11\bin\keytool.exe" -genkeypair -v -keystore "%USERPROFILE%\keys\banjotuning-upload.jks" -alias upload -keyalg RSA -keysize 2048 -validity 10000 -dname "CN=Banjo Tuning Helper, O=Otis"
```

It asks for a password (twice). `-dname` is the "Signed by" label stored in the certificate:
**anyone can read it from a published APK**, so choose what you're happy to show. `CN` is a name,
`O` an organisation; include only the fields you want (leave out `-dname` and keytool asks
for each field instead, filling skipped ones with "Unknown").

Builds up to 0.3.0 were signed with the debug key, so switching to this key needs one uninstall
and reinstall on each phone.

## Publishing on Google Play

Play takes an **AAB** (Android App Bundle), not an APK: `python tools/build_apk.py --play`
→ `build\aab\banjotuning.aab`, signed with the same release key. Phones can't install an AAB
directly; Play turns it into a download sized for each phone (about a third of the APK).

**Decide before the first upload (can't be changed afterwards):**
- [ ] The app ID `com.otis.banjotuning` is permanent once the app is on Play.
- [ ] Who holds the final signing key. Play re-signs apps with a key Google keeps
      ("Play App Signing"), and your key becomes the **upload key**. If you'll keep posting APKs on GitHub
      too, choose to **use your existing key** when Play asks, so Play and GitHub copies can update each
      other; otherwise people switching between them would have to uninstall first.

**Start early (these take calendar time):**
- [ ] Create a personal Google Play developer account: one-time US$25 fee plus identity verification (days).
- [ ] Find **at least 12 testers** (each needs a Google account and an Android phone). New personal accounts
      must run a **closed test** with 12+ testers opted in for **14 days in a row** before Play allows a
      public release.

**Store listing and Play Console forms:**
- [ ] Privacy policy URL: https://github.com/BanzaiOtis/banjo_tuning/blob/main/PRIVACY.md
      (check GitHub Issues is turned on, since the policy points to it for contact).
- [ ] Data safety form: the app collects and shares **no data**.
- [ ] Content rating questionnaire, target audience, app category (Music & Audio).
- [ ] Graphics: 512×512 icon, 1024×500 feature graphic, at least 2 phone screenshots.
- [ ] Short and full description.

**Each Play release:**
1. Bump the version and build number as in **Releasing a new version** (Play rejects a build number
   it has already seen). The first public release is planned as **1.0.0**.
2. `python tools/build_apk.py --play`, then upload `build\aab\banjotuning.aab` in Play Console,
   first to the **internal testing** track (installs from Play on your own phone), then promote it.
3. Paste the release's changes into "What's new".

Play also requires apps to target a recent Android version (currently Android 16 / API 36 for new
apps and updates). Flet sets this; keeping Flet up to date (`pip install -U "flet[all]" flet-audio`)
about once a year keeps the app eligible.
