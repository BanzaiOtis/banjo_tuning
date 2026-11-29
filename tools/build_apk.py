"""Build the Android APK.

Run from the repo root, in Anaconda Prompt with the banjo environment active:

    python tools/build_apk.py         release build, signed with your release ("upload") key
    python tools/build_apk.py --dev   dev build: no password, installs ALONGSIDE the real app

Release builds ask for the key's password (nothing is shown as you type, and nothing is
saved), run `flet build apk`, then check the APK really was signed with your key and not
Android's debug key. Output: build\\apk\\

Dev builds are signed with Android's debug key (no password) and get their own app ID
(com.otis.banjotuning.dev) and name ("Banjo Tuning (dev)"), so Android treats them as a
separate app: install, reinstall or uninstall them freely without touching the real app
or its saved tunings. The dev app has its own (separate) saved data.
Output: build\\apk-dev\\banjotuning-dev.apk

Where the release key lives (outside the repo, so it can never be committed):
    %USERPROFILE%\\keys\\banjotuning-upload.jks
To keep it somewhere else, set the FLET_ANDROID_SIGNING_KEY_STORE environment variable
to its full path. Back up the key file AND its password: without them you can't
publish updates that install over the existing app.
"""
import argparse
import getpass
import glob
import os
import shutil
import subprocess
import sys

HOME = os.path.expanduser("~")
DEFAULT_KEY_STORE = os.path.join(HOME, "keys", "banjotuning-upload.jks")
KEY_ALIAS = "upload"
REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

DEV_BUNDLE_ID = "com.otis.banjotuning.dev"
DEV_PRODUCT = "Banjo Tuning (dev)"
DEV_ARTIFACT = "banjotuning-dev"  # file name: build\apk-dev\banjotuning-dev.apk


def find_flet() -> str | None:
    """The `flet` command of this Python environment (`python -m flet` doesn't work)."""
    env_dir = os.path.dirname(sys.executable)
    for candidate in (os.path.join(env_dir, "Scripts", "flet.exe"), os.path.join(env_dir, "flet")):
        if os.path.isfile(candidate):
            return candidate
    return shutil.which("flet")


def find_apksigner() -> tuple[str, dict] | None:
    """apksigner and a JAVA_HOME for it, from the SDK/JDK that Flet installed."""
    signers = sorted(glob.glob(os.path.join(HOME, "Android", "sdk", "build-tools", "*", "apksigner.bat")))
    if not signers:
        return None
    env = dict(os.environ)
    if not env.get("JAVA_HOME"):
        jdks = sorted(glob.glob(os.path.join(HOME, "java", "*")))
        if jdks:
            env["JAVA_HOME"] = jdks[-1]
    return signers[-1], env


def check_signature(apk: str, dev: bool) -> bool:
    """Print who signed the APK; False if it's not the kind of key this build should use."""
    found = find_apksigner()
    if not found:
        print("Couldn't find apksigner to check the signature; skipping the check.")
        return True
    apksigner, env = found
    out = subprocess.run([apksigner, "verify", "--print-certs", apk],
                         capture_output=True, text=True, env=env)
    text = out.stdout + out.stderr
    owner = next((line.split(":", 1)[1].strip() for line in text.splitlines()
                  if "certificate DN" in line), None)
    if out.returncode != 0 or owner is None:
        print("Signature check failed:\n" + text)
        return False
    print(f"Signed by: {owner}")
    is_debug = "Android Debug" in owner
    if dev and not is_debug:
        print("WARNING: expected the debug key for a dev build.")
        return False
    if not dev and is_debug:
        print("WARNING: this APK is signed with the DEBUG key, not your release key.")
        return False
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Build the Banjo Tuning Helper APK.")
    parser.add_argument("--dev", action="store_true",
                        help="debug-signed dev build (no password) that installs alongside the real app")
    args = parser.parse_args()

    flet = find_flet()
    if not flet:
        print("Couldn't find the flet command. Did you run `conda activate banjo` first?")
        return 1

    # Start from a clean slate so a signing setting left in the environment can't leak in.
    env = {k: v for k, v in os.environ.items() if not k.startswith("FLET_ANDROID_SIGNING_")}
    env["PYTHONUTF8"] = "1"  # Flet prints emoji; without this it crashes when output is redirected
    command = [flet, "build", "apk"]

    if args.dev:
        out_dir = os.path.join(REPO, "build", "apk-dev")
        command += ["--bundle-id", DEV_BUNDLE_ID, "--product", DEV_PRODUCT,
                    "--artifact", DEV_ARTIFACT, "--output", out_dir]
    else:
        out_dir = os.path.join(REPO, "build", "apk")
        key_store = os.environ.get("FLET_ANDROID_SIGNING_KEY_STORE", DEFAULT_KEY_STORE)
        if not os.path.isfile(key_store):
            print(f"No signing key found at {key_store}")
            print("Create one first (see 'Signing key' in README.md), or use --dev for a test build.")
            return 1
        password = getpass.getpass(f"Password for {os.path.basename(key_store)}: ")
        if not password:
            print("No password given; stopping.")
            return 1
        env["FLET_ANDROID_SIGNING_KEY_STORE"] = key_store
        env["FLET_ANDROID_SIGNING_KEY_ALIAS"] = os.environ.get("FLET_ANDROID_SIGNING_KEY_ALIAS", KEY_ALIAS)
        env["FLET_ANDROID_SIGNING_KEY_STORE_PASSWORD"] = password  # Flet uses it for the key too

    result = subprocess.run(command, cwd=REPO, env=env)
    if result.returncode != 0:
        print("\nBuild failed: see the messages above (a wrong password shows up as a keystore error).")
        return result.returncode

    apks = sorted(glob.glob(os.path.join(out_dir, "*.apk")), key=os.path.getmtime)
    if not apks:
        print(f"Build finished but no APK was found in {out_dir}.")
        return 1
    apk = os.path.normpath(apks[-1])
    print(f"\nBuilt {apk}")
    return 0 if check_signature(apk, args.dev) else 1


if __name__ == "__main__":
    sys.exit(main())
