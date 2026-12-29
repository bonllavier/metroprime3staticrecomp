#!/usr/bin/env python3
"""Copy the start-up screens and the default configuration next to a built executable.

usage: install_runtime_defaults.py BUILD_DIR [--no-reshade]

The screens replace the Wii Remote strap screen (the list of package_release.ps1: RM3E01 and Trilogy
hashes); the executable installs them into UserData/texture_replacements on start-up. The configuration is
the template of package_release.ps1, so every build ships the same defaults; the runtime copies it to
UserData/Config.toml on the first run only.
"""
import argparse
import re
import shutil
import sys
from pathlib import Path

RECOMP = Path(__file__).resolve().parents[1]
SCREENS = RECOMP / "third_party/WiiCompiled/runtime/assets/texture_replacements/strap_screen"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("build_dir", type=Path)
    parser.add_argument("--no-reshade", action="store_true", help="drop the [reshade] section (not part of the Linux port)")
    args = parser.parse_args()
    source = (RECOMP / "tools/package_release.ps1").read_text(encoding="utf-8-sig").replace("\r\n", "\n")

    images = sorted(set(re.findall(r"tex1_832x456_[0-9a-f]{16}_14\.png", source)))
    if len(images) != 8:
        sys.exit(f"Expected 8 start-up screens in package_release.ps1, found {len(images)}")
    target = args.build_dir / "texture_replacements/strap_screen"
    target.mkdir(parents=True, exist_ok=True)
    for image in images:
        shutil.copyfile(SCREENS / image, target / image)

    match = re.search(r"@'\n(# Corruption_3 PC - default configuration.*?)\n'@ \| Set-Content[^\n]*Config\.default\.toml", source, re.S)
    if not match:
        sys.exit("Config.default.toml template not found in package_release.ps1")
    text = match.group(1) + "\n"
    if args.no_reshade:
        text = re.sub(r"\[reshade\]\n(?:[^\[\n][^\n]*\n|\n)*", "", text)
    if "[prime]" not in text or "keyboard_icons = true" not in text or ("[reshade]" in text) == args.no_reshade:
        sys.exit("Unexpected Config.default.toml template")
    with open(args.build_dir / "Config.default.toml", "w", encoding="utf-8", newline="\n") as output:
        output.write(text)


if __name__ == "__main__":
    main()
