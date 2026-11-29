"""Build the Android app.

Run from the repo root, in Anaconda Prompt with the banjo environment active:

    python tools/build_apk.py          release APK, signed with your release ("upload") key
    python tools/build_apk.py --play   release AAB for Google Play, signed with the same key
    python tools/build_apk.py --dev    dev APK: no password, installs ALONGSIDE the real app

Release builds (APK and AAB) ask for the key's password (nothing is shown as you type, and
nothing is saved), run `flet build`, then check the file really was signed with your key
and not Android's debug key.
    APK output: build\\apk\\banjotuning.apk   (install directly, or attach to a GitHub release)
    AAB output: build\\aab\\banjotuning.aab   (upload to Google Play; phones can't install it directly)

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


def java_env() -> dict:
    """The environment with JAVA_HOME pointing at the JDK Flet installed (if not already set)."""
    env = dict(os.environ)
    if not env.get("JAVA_HOME"):
        jdks = sorted(glob.glob(os.path.join(HOME, "java", "*")))
        if jdks:
            env["JAVA_HOME"] = jdks[-1]
    return env


def signer_of(path: str) -> str | None:
    """Who signed an APK or AAB (the certificate's "Signed by" label), or None if unreadable."""
    env = java_env()
    if path.endswith(".aab"):
        # AABs are signed like a .jar file, so the JDK's keytool can read them.
        keytool = os.path.join(env.get("JAVA_HOME", ""), "bin", "keytool.exe")
        if not os.path.isfile(keytool):
            keytool = shutil.which("keytool")
        if not keytool:
            print("Couldn't find keytool to check the signature.")
            return None
        out = subprocess.run([keytool, "-printcert", "-jarfile", path], capture_output=True, text=True)
        prefix = "Owner:"
    else:
        signers = sorted(glob.glob(os.path.join(HOME, "Android", "sdk", "build-tools", "*", "apksigner.bat")))
        if not signers:
            print("Couldn't find apksigner to check the signature.")
            return None
        out = subprocess.run([signers[-1], "verify", "--print-certs", path],
                             capture_output=True, text=True, env=env)
        prefix = "Signer #1 certificate DN:"
    for line in (out.stdout + out.stderr).splitlines():
        if line.strip().startswith(prefix):
            return line.split(":", 1)[1].strip()
    print("Signature check failed:\n" + out.stdout + out.stderr)
    return None


def check_signature(path: str, dev: bool) -> bool:
    """Print who signed the file; False if it's not the kind of key this build should use."""
    owner = signer_of(path)
    if owner is None:
        return False
    print(f"Signed by: {owner}")
    is_debug = "Android Debug" in owner
    if dev and not is_debug:
        print("WARNING: expected the debug key for a dev build.")
        return False
    if not dev and is_debug:
        print("WARNING: this is signed with the DEBUG key, not your release key.")
        return False
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Build the Banjo Tuning Helper app.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dev", action="store_true",
                      help="debug-signed dev APK (no password) that installs alongside the real app")
    mode.add_argument("--play", action="store_true",
                      help="release AAB to upload to Google Play")
    args = parser.parse_args()

    flet = find_flet()
    if not flet:
        print("Couldn't find the flet command. Did you run `conda activate banjo` first?")
        return 1

    # Start from a clean slate so a signing setting left in the environment can't leak in.
    env = {k: v for k, v in os.environ.items() if not k.startswith("FLET_ANDROID_SIGNING_")}
    env["PYTHONUTF8"] = "1"  # Flet prints emoji; without this it crashes when output is redirected

    kind = "aab" if args.play else "apk"
    command = [flet, "build", kind]

    if args.dev:
        out_dir = os.path.join(REPO, "build", "apk-dev")
        command += ["--bundle-id", DEV_BUNDLE_ID, "--product", DEV_PRODUCT,
                    "--artifact", DEV_ARTIFACT, "--output", out_dir]
    else:
        out_dir = os.path.join(REPO, "build", kind)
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

    built = sorted(glob.glob(os.path.join(out_dir, f"*.{kind}")), key=os.path.getmtime)
    if not built:
        print(f"Build finished but no .{kind} file was found in {out_dir}.")
        return 1
    path = os.path.normpath(built[-1])
    print(f"\nBuilt {path}")
    return 0 if check_signature(path, args.dev) else 1


if __name__ == "__main__":
    sys.exit(main())
