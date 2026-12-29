#!/usr/bin/env python3
"""Link third_party/WiiCompiled/generated to the RM3E01_00 translation, where the runtime's CMake reads it.

A directory junction on Windows (no privileges needed), a symbolic link elsewhere. A link or folder that
already leads to a translation is left as it is.
"""
import os
import subprocess
import sys
from pathlib import Path

RECOMP = Path(__file__).resolve().parents[1]
TARGET = RECOMP / "generated/RM3E01_00_conservative"
LINK = RECOMP / "third_party/WiiCompiled/generated"


def main():
    if not (TARGET / "base_translation_output.json").exists():
        sys.exit(f"Missing base translation in {TARGET}: run translate-recursive first (DEVELOPING.md, section 5).")
    if LINK.exists():
        if not LINK.samefile(TARGET):
            sys.exit(f"{LINK} does not lead to {TARGET}; remove it and run the build again.")
        return
    if os.path.lexists(LINK):
        sys.exit(f"{LINK} is a broken link; remove it and run the build again.")
    if os.name == "nt":
        subprocess.run(["cmd", "/c", "mklink", "/J", str(LINK), str(TARGET)], check=True, stdout=subprocess.DEVNULL)
    else:
        LINK.symlink_to(TARGET, target_is_directory=True)
    print(f"linked {LINK} -> {TARGET}")


if __name__ == "__main__":
    main()
