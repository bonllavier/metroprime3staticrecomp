#!/usr/bin/env bash
# Packages the public Linux release of Corruption_3 PC: two archives of the same version, as on Windows
# (package_release.ps1; decision of 16/11/2026, recomp/docs/publicacion_github.md):
#   dist/Corruption_3-PC-vX.Y.Z-linux-x86_64.tar.gz                everything for Metroid Prime 3: Corruption (USA)
#   dist/Corruption_3-PC-vX.Y.Z-linux-x86_64-Trilogy-addon.tar.gz  only the two Metroid Prime Trilogy (USA) binaries,
#                                                                  extracted by the player into the main folder
# Each with a .sha256. tar keeps the executable bit, which a zip would lose.
#
#   source /mnt/mp3port/env.sh
#   recomp/tools/package_release_linux.sh [--build-dir DIR] [--out DIR] [--publish DIR] [--layout-test] [--perf-capture]
#
# The build must be public (build_prime_runtime.sh without --qa; Trilogy: build_trilogy.py --public, which
# installs both binaries next to "Corruption_3 PC"). --layout-test packages the local test build only to
# check the archives' layout: it skips the QA and diagnostics checks and its archives are not releases.
# --publish names the public repository folder (README, CHANGELOG, LICENSE...; default <root>/publish, which
# only the Windows working copy has).
# --perf-capture packages a performance-capture build (MKW_PRIME_PERF_CAPTURE=ON, for one tester's slowdown):
# only the main archive, named ...-perf-capture-linux-x86_64, with F8 capture instructions; not a release.
set -euo pipefail

root=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
build_dir=${MP3_BUILD_DIR:-${MP3PORT:-/mnt/mp3port}/builds/RM3E01_00_runtime_linux}
out=$root/dist
layout_test=0
perf_capture=0
publish=$root/publish
while [[ $# -gt 0 ]]; do
    case $1 in
        --build-dir) build_dir=$2; shift 2 ;;
        --out) out=$2; shift 2 ;;
        --publish) publish=$2; shift 2 ;;
        --layout-test) layout_test=1; shift ;;
        --perf-capture) perf_capture=1; shift ;;
        *) echo "unknown argument: $1" >&2; exit 2 ;;
    esac
done
die() { echo "package_release_linux: $*" >&2; exit 1; }

header=$root/recomp/third_party/WiiCompiled/runtime/include/prime_port_version.h
version=$(sed -n 's/^#define PRIME_PORT_VERSION "\([^"]*\)".*/\1/p' "$header")
[[ -n $version ]] || die "PRIME_PORT_VERSION not found in $header"
main_name=Corruption_3-PC-v$version-linux-x86_64
(( perf_capture )) && main_name=Corruption_3-PC-v$version-perf-capture-linux-x86_64
addon_name=Corruption_3-PC-v$version-linux-x86_64-Trilogy-addon
main_stage=$out/$main_name
addon_stage=$out/$addon_name
rm -rf "$main_stage" "$addon_stage"
mkdir -p "$main_stage/docs" "$addon_stage"

# The three binaries: checks as on Windows (no QA tools, no diagnostics), debug sections stripped.
strip_tool=$(command -v llvm-strip || command -v strip) || die 'llvm-strip or strip is needed'
check_binary() {
    local file=$1 name=$2
    [[ -f $file ]] || die "missing $file (Trilogy: run recomp/tools/trilogy/build_trilogy.py --public)"
    [[ -x $file ]] || die "$file is not executable"
    if (( ! layout_test )); then
        grep -q MKW_PRIME_QA_TOOLS_ENABLED_BUILD "$file" && die "$name was built with the QA tools; rebuild without --qa"
        local markers=('[host-stall]' 'others_over_ms' '[gpu-time]' '[post-ssao]' 'Game performance [F9]'
                       'WII_COMPILED_PRIME_PERFORMANCE_TRACE' 'WII_COMPILED_GPU_TIMING' 'capture_%Y%m%d')
        if (( perf_capture )); then
            # The capture's own GPU timing is expected; the other diagnostics still must not be there.
            grep -qF '(performance capture build)' "$file" || die "$name is not a performance-capture build"
            markers=('[host-stall]' 'others_over_ms' 'Game performance [F9]' 'WII_COMPILED_PRIME_PERFORMANCE_TRACE'
                     'WII_COMPILED_GPU_TIMING' 'capture_%Y%m%d')
        else
            grep -qF '(performance capture build)' "$file" && die "$name is a performance-capture build"
        fi
        for marker in "${markers[@]}"; do
            grep -qF -- "$marker" "$file" && die "$name still carries diagnostics: $marker"
        done
        grep -qF "$version" "$file" || die "$name does not carry version $version; rebuild after bumping the version"
    fi
    return 0
}
copy_binary() {
    local name=$1 destination=$2
    check_binary "$build_dir/$name" "$name"
    cp -f "$build_dir/$name" "$destination/$name"
    "$strip_tool" --strip-debug "$destination/$name"
    chmod 755 "$destination/$name"
}
copy_binary 'Corruption_3 PC' "$main_stage"
if (( ! perf_capture )); then
    copy_binary 'Corruption_3 Trilogy Menu' "$addon_stage"
    copy_binary 'Corruption_3 Trilogy MP3' "$addon_stage"
fi

# Shared libraries the build placed next to the binary (Dawn, SDL3, libpng...), runtime data and the
# start-up screens, as build_prime_runtime.sh leaves them.
shopt -s nullglob
for library in "$build_dir"/*.so "$build_dir"/*.so.*; do cp -fP "$library" "$main_stage/"; done
shopt -u nullglob
for asset in dsp_coef.bin cacert.pem initial_pipeline_cache.db Config.default.toml; do
    [[ -f $build_dir/$asset ]] || die "missing $build_dir/$asset"
    cp -f "$build_dir/$asset" "$main_stage/"
done
[[ -d $build_dir/wii_bootstrap ]] || die "missing $build_dir/wii_bootstrap"
cp -r "$build_dir/wii_bootstrap" "$main_stage/"
mkdir -p "$main_stage/texture_replacements"
cp -r "$build_dir/texture_replacements/strap_screen" "$main_stage/texture_replacements/"
echo 'UserData, Reports and caches are kept in this folder.' > "$main_stage/portable.txt"
mkdir -p "$main_stage/game"
echo 'Put your Metroid Prime 3: Corruption (USA) or Metroid Prime Trilogy (USA) disc image (.iso or .rvz) here.' \
    > "$main_stage/game/PUT_YOUR_DISC_IMAGE_HERE.txt"


# recomplauncher.json (issue #29) goes next to the executable, as on Windows.
for doc in README.md CHANGELOG.md LICENSE THIRD-PARTY-NOTICES.md recomplauncher.json; do
    [[ -f $publish/$doc ]] || die "missing $publish/$doc"
    cp -f "$publish/$doc" "$main_stage/"
done
for doc in controls.md custom_textures.md development.md troubleshooting.md; do cp -f "$publish/docs/$doc" "$main_stage/docs/"; done
if (( ! layout_test )); then
    grep -q "^## v$version\b" "$main_stage/CHANGELOG.md" || die "CHANGELOG.md has no '## v$version' section"
fi

if (( ! perf_capture )); then
cat > "$addon_stage/README - Trilogy add-on.txt" <<EOF
Corruption_3 PC v$version - Metroid Prime Trilogy add-on (Linux)

This archive adds Metroid Prime Trilogy (USA, game ID R3ME01) to Corruption_3 PC. Only the Metroid Prime 3
of that disc runs; Metroid Prime and Metroid Prime 2 are not part of the port.

1. Install Corruption_3 PC v$version first ($main_name.tar.gz).
2. Extract this archive into that same folder, next to "Corruption_3 PC":
     tar -xzf $addon_name.tar.gz -C <your Corruption_3 PC folder> --strip-components=1
   It contains "Corruption_3 Trilogy Menu" and "Corruption_3 Trilogy MP3" (both executable).
3. Start "Corruption_3 PC" and choose your Metroid Prime Trilogy (USA) disc image (.iso or .rvz),
   or change it in F1 > Diagnostics. The Trilogy menu opens, where saves are handled, and it starts
   Metroid Prime 3.

Both archives must be the same version: when you update Corruption_3 PC, download the add-on of the new
version too and extract it over the folder after the main archive. A mismatch is reported at start-up.
F1 > Info shows whether the add-on is installed. RetroAchievements are not available with the Trilogy disc.

No game data is included: the port reads your own disc image, which it never modifies.
Project page and documentation: https://github.com/bonllavier/Corruption_3-PC
EOF
cp -f "$publish/LICENSE" "$publish/THIRD-PARTY-NOTICES.md" "$addon_stage/"
fi

# Every library the binaries need must come from the system or from the package itself ($ORIGIN), never from
# the build tree. The Trilogy binaries are checked from the main folder, where the player extracts them.
binaries=("$main_stage/Corruption_3 PC")
(( perf_capture )) || binaries+=("$addon_stage/Corruption_3 Trilogy Menu" "$addon_stage/Corruption_3 Trilogy MP3")
for binary in "${binaries[@]}"; do
    name=$(basename "$binary")
    runpath=$(readelf -d "$binary" | sed -n 's/.*(RUNPATH).*\[\(.*\)\]/\1/p')
    [[ -z $runpath || $runpath == '$ORIGIN' ]] || die "$name has RUNPATH '$runpath'; rebuild so it is \$ORIGIN"
    cp -f "$binary" "$main_stage/.ldd-check"
    resolved=$(cd "$main_stage" && env -u LD_LIBRARY_PATH ldd ./.ldd-check)
    rm -f "$main_stage/.ldd-check"
    if grep -q 'not found' <<<"$resolved"; then die "$name: unresolved libraries: $(grep 'not found' <<<"$resolved")"; fi
    if grep -qF "$build_dir" <<<"$resolved"; then die "$name loads libraries from the build tree: $resolved"; fi
done

cat > "$main_stage/README - Linux.txt" <<EOF
Corruption_3 PC v$version for Linux (x86_64)

README.md describes the port and its options. It is written for Windows: read "Corruption_3 PC" where it
says "Corruption_3 PC.exe". On Linux:

- Requirements: a 64-bit distribution with glibc 2.35 or newer (for example Ubuntu 22.04, Debian 12 or
  Fedora 36 and later), a GPU with a Vulkan driver, and PipeWire, PulseAudio or ALSA for sound. X11 and
  Wayland both work.
- Start: extract the archive, keep the folder together and run, from that folder:
    ./"Corruption_3 PC"
  libpng comes with the package; everything else is a system library.
- Disc image: the first start asks for your Metroid Prime 3: Corruption (USA) or Metroid Prime Trilogy (USA)
  disc image (.iso or .rvz). You can also put it in the game folder, or name it on the command line:
    ./"Corruption_3 PC" --iso "/path/to/Metroid Prime 3 - Corruption (USA).rvz"
- The first start compiles the shaders, which takes several minutes (a red notice counts them down). Later
  starts reuse the cache and take about 15 seconds.
- Saves, settings, the shader cache, logs and bug reports (F12, or F1 > Diagnostics > Create bug report if
  your desktop takes F12) stay in UserData inside this folder. Extract a new version over this folder to
  keep them.
- RetroAchievements: the login is remembered through the desktop's secret service (GNOME Keyring, KWallet);
  without one you sign in at every start. The update check needs libcurl.
- Metroid Prime Trilogy (USA): extract the Trilogy add-on of the same version into this folder
  (see "README - Trilogy add-on.txt" in that archive).

No game data is included: the port reads your own disc image, which it never modifies.
Project page and documentation: https://github.com/bonllavier/Corruption_3-PC
EOF

if (( perf_capture )); then
cat > "$main_stage/README - PERFORMANCE CAPTURE.txt" <<EOF
Corruption_3 PC v$version - performance capture build (Linux)

This is a special build to find out why the game runs slowly on your PC. It plays exactly like v$version
and only Metroid Prime 3: Corruption (USA) is supported (no Trilogy add-on).

1. Extract it to a NEW folder (not over your normal install), then start ./"Corruption_3 PC".
   The first start compiles the shaders again: wait until the red notice is gone.
   Keep your usual settings: you can copy your UserData/Config.toml and your save (UserData/NAND) from your
   normal folder into this one before starting.
2. Go to a place where the game is slow (for example the G.F.S. Olympus or Norion).
3. Press F8. A red notice counts 60 seconds: keep playing normally in that area until it ends.
4. A report is then saved automatically to UserData/Reports (report_<date>.zip) and the folder opens.
   Attach that zip to the GitHub issue.

What the capture records, for these 60 seconds only: where the game's threads spend their time (CPU
samples of this program, no other program), how long the GPU takes per frame and per graphics effect,
the GPU load and clocks, the CPU clocks and your power profile (governor, AC/battery). The zip also holds
the usual F12 report (screenshot, this run's log, Config.toml, system summary and your save). No personal
files are included; you can open the zip first.
EOF
fi

# Nothing of the game or of the player, no credentials (the same rules as package_release.ps1).
bad=$(find "$main_stage" "$addon_stage" \( -name UserData -o -name save.bin -o -name banner.bin -o -name 'Config.toml' \
      -o -name retroachievements.dat -o -iname '*.iso' -o -iname '*.rvz' -o -iname '*.wbfs' -o -iname '*.dol' \
      -o -iname '*.rel' -o -iname '*.rso' -o -iname '*.pak' -o -name '*.log' \) -print)
[[ -z $bad ]] || die "game, player or private data in the staged folders: $bad"
if (( ! perf_capture )); then
addon_files=$(cd "$addon_stage" && find . -type f | LC_ALL=C sort | tr '\n' '|')
[[ $addon_files == './Corruption_3 Trilogy MP3|./Corruption_3 Trilogy Menu|./LICENSE|./README - Trilogy add-on.txt|./THIRD-PARTY-NOTICES.md|' ]] \
    || die "unexpected add-on contents: $addon_files"
fi

# Files copied from NTFS (publish/) arrive executable: only the binaries and libraries keep the bit.
find "$main_stage" "$addon_stage" -type d -exec chmod 755 {} +
find "$main_stage" "$addon_stage" -type f ! -name 'Corruption_3 *' ! -name '*.so*' -exec chmod 644 {} +

write_tar() {
    local name=$1
    local archive=$out/$name.tar.gz
    rm -f "$archive" "$archive.sha256"
    tar -C "$out" --owner=0 --group=0 --numeric-owner -czf "$archive" "$name"
    (cd "$out" && sha256sum "$name.tar.gz" > "$name.tar.gz.sha256")
    echo "$archive ($(du -m "$archive" | cut -f1) MB) sha256 $(cut -d' ' -f1 "$archive.sha256")"
}
echo "release: $(write_tar "$main_name")"
if (( perf_capture )); then
    rm -rf "$addon_stage"
    echo 'PERFORMANCE CAPTURE BUILD: for a tester, not a release.'
else
    echo "addon:   $(write_tar "$addon_name")"
fi
(( layout_test )) && echo 'LAYOUT TEST ONLY: built from the local test build; these archives are not releases.'
exit 0
