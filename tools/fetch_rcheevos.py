#!/usr/bin/env python3
"""Clone rcheevos (RetroAchievements client, MIT) at the pinned commit into recomp/.tools/rcheevos.

CMake builds the port without achievements, and without an error, when this folder is missing. The build
scripts call this; an existing checkout is left as it is.
"""
import subprocess
import sys
from pathlib import Path

TARGET = Path(__file__).resolve().parents[1] / ".tools/rcheevos"
TAG, COMMIT = "v12.5.0", "1433173220a7eaede6a9ed7a18e94117be1821e0"


def main():
    if (TARGET / "include/rc_client.h").exists():
        return
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    if not (TARGET / ".git").exists():
        subprocess.run(["git", "clone", "--quiet", "--no-checkout", "--depth", "1", "--branch", TAG,
                        "https://github.com/RetroAchievements/rcheevos.git", str(TARGET)], check=True)
    head = subprocess.run(["git", "-C", str(TARGET), "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()
    if head != COMMIT:
        sys.exit(f"rcheevos {TAG} is {head}, expected {COMMIT}")
    subprocess.run(["git", "-C", str(TARGET), "reset", "--quiet", "--hard", COMMIT], check=True)
    print(f"rcheevos {TAG} ready in {TARGET}")


if __name__ == "__main__":
    main()
